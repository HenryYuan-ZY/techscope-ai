"""Exercise report authoring, review, and all three downloads in Chromium."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from pptx import Presentation
from pypdf import PdfReader


def document_text(pdf, pptx):
    return (
        "\n".join(page.extract_text() for page in PdfReader(BytesIO(pdf)).pages),
        "\n".join(shape.text for slide in Presentation(BytesIO(pptx)).slides
                  for shape in slide.shapes if shape.has_text_frame),
    )


def verify(url, output):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path="/usr/bin/chromium")
        page = browser.new_page(accept_downloads=True, viewport={"width": 1440, "height": 1100})
        page.goto(url, wait_until="commit", timeout=30000)
        tab = page.get_by_role("tab", name="Executive Reporting", exact=True)
        expect(tab).to_be_visible(timeout=40000)
        tab.click()
        panel = page.get_by_role("tabpanel", name="Executive Reporting")

        for label, option in (("Focus issuer", "Dell"), ("Strategic analysis", "Generate local Qwen inference")):
            panel.get_by_role("combobox", name=label).click()
            page.get_by_role("option", name=option, exact=True).click()
        panel.get_by_role("button", name="Generate executive report").click()
        expect(panel.get_by_text("AI inference for review", exact=True)).to_be_visible(timeout=110000)
        expect(panel.get_by_role("button", name="Download executive PDF")).to_be_visible(timeout=20000)

        def download(label):
            button = panel.get_by_role("button", name=label, exact=True)
            expect(button).to_have_count(1, timeout=15000)
            with page.expect_download() as event:
                button.click()
            return event.value.path().read_bytes()

        draft = json.loads(download("Download report audit JSON"))
        ai = draft["snapshot"]["ai"]
        assert draft["status"] == "Draft" and ai["mode"] == "local"
        assert ai["takeaway"] and not ai["issues"] and ai["model"] == "qwen2.5-1.5b-instruct"
        assert "D26-ISG" in ai["citations"] or "D26-CSG" in ai["citations"]
        assert draft["inputs"]["focus"] == "Dell"
        assert draft["document_export_available"] and not draft["ai_in_documents"]
        for content in document_text(download("Download executive PDF"), download("Download editable PowerPoint")):
            assert "DRAFT" in content and ai["takeaway"] not in content
        (output / "draft-audit.json").write_text(json.dumps(draft, indent=2), encoding="utf-8")

        panel.get_by_role("textbox", name="Report review note").fill("Browser regression review of snapshot and cited filing.")
        panel.get_by_role("button", name="Save report review").click()
        expect(panel.get_by_text("Report status:", exact=False)).to_contain_text("Confirmed")
        for label, name, magic in (
            ("Download executive PDF", "dell-fy2026-executive.pdf", b"%PDF"),
            ("Download editable PowerPoint", "dell-fy2026-executive.pptx", b"PK"),
            ("Download report audit JSON", "dell-fy2026-audit.json", b"{"),
        ):
            data = download(label)
            assert data.startswith(magic)
            (output / name).write_bytes(data)
        final = json.loads((output / "dell-fy2026-audit.json").read_text())
        assert final["snapshot_sha256"] == draft["snapshot_sha256"] and final["status"] == "Confirmed"
        assert final["ai_in_documents"]
        for content in document_text((output / "dell-fy2026-executive.pdf").read_bytes(),
                                     (output / "dell-fy2026-executive.pptx").read_bytes()):
            assert "CONFIRMED" in content
            assert ai["takeaway"] in " ".join(content.split())
        page.screenshot(path=output / "executive-reporting.png", animations="disabled")
        panel.get_by_text("Preview report and citations", exact=True).click()
        expect(panel.get_by_test_id("stVegaLiteChart").first).to_be_visible(timeout=20000)

        page.reload(wait_until="commit", timeout=30000)
        expect(tab).to_be_visible(timeout=40000)
        tab.click()
        portal = panel.get_by_role("combobox", name="Open saved executive report")
        expect(portal).to_be_visible(timeout=20000)
        expect(panel.get_by_text("Report status:", exact=False)).to_contain_text("Confirmed")
        for label, option in (("Focus issuer", "Dell"), ("Strategic analysis", "Generate local Qwen inference")):
            page.get_by_role("combobox", name=label).click()
            page.get_by_role("option", name=option, exact=True).click()
        panel.get_by_role("button", name="Generate executive report").click()
        expect(panel.get_by_text("Report status:", exact=False)).to_contain_text("Draft", timeout=110000)
        panel.get_by_text("Rejected", exact=True).click()
        panel.get_by_role("textbox", name="Report review note").fill("QA test of rejection and suppression of document downloads.")
        panel.get_by_role("button", name="Save report review").click()
        expect(panel.get_by_text("Report status:", exact=False)).to_contain_text("Rejected")
        expect(panel.get_by_role("button", name="Download executive PDF")).to_have_count(0)
        expect(panel.get_by_role("button", name="Download editable PowerPoint")).to_have_count(0)
        rejected = json.loads(download("Download report audit JSON"))
        assert rejected["inputs"]["ai_mode"] == "local" and not rejected["document_export_available"]
        (output / "rejected-audit.json").write_text(json.dumps(rejected, ensure_ascii=False, indent=2), encoding="utf-8")
        browser.close()
    print("Browser report creation, local AI, review, downloads and persistence passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8501/")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    verify(args.url, args.output)
