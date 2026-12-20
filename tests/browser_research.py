"""End-to-end second-phase acceptance against a running app and local model."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def verify(url, chromium_path, output):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chromium_path)
        page = browser.new_page(viewport={"width": 1440, "height": 1700}, accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        research = page.get_by_role("tab", name="AI research", exact=True)
        panel = page.get_by_role("tabpanel", name="AI research", exact=True)

        def run(question, mode):
            panel.get_by_role("textbox", name="Research question").fill(question)
            panel.get_by_text(mode, exact=True).click()
            panel.get_by_role("button", name="Run research").click()

        def export():
            button = panel.get_by_role("button", name="Download run record", exact=True)
            expect(button).to_have_count(1, timeout=15000)
            with page.expect_download() as download:
                button.click()
            return json.loads(download.value.path().read_text(encoding="utf-8"))

        page.goto(url, wait_until="commit", timeout=20000)
        expect(research).to_be_visible(timeout=30000)
        research.click()
        overview = panel.get_by_text("Structured analysis for the current selection", exact=True)
        overview.click()
        for title in ("Financial performance", "Growth drivers", "Competitive strategy"):
            expect(panel.get_by_role("heading", name=title, exact=True)).to_be_visible()
        expect(panel.get_by_role("link", name="HP Inc. FY2026 Form 10-K · Item 7, Personal Systems")).to_be_visible()
        overview.click()
        question = "What drove Dell’s FY2026 revenue growth?"
        run(question, "Generative AI · local Qwen")
        expect(panel.get_by_text("AI-generated inference")).to_be_visible(timeout=110000)
        expect(panel.get_by_text("AI-optimized servers", exact=False).first).to_be_visible()
        expect(panel.get_by_role("link", name="Dell FY2026 Form 10-K · Item 7, Results of Operations").first).to_be_visible()
        live = export()
        assert live["model"] == "qwen2.5-1.5b-instruct" and not live["issues"]
        assert "D26-ISG" in live["citations"] and live["takeaway"]
        (output / "live-research-example.json").write_text(json.dumps(live, indent=2, ensure_ascii=False), encoding="utf-8")
        page.locator(".ts-masthead").evaluate("(element) => element.scrollIntoView({block: 'start'})")
        page.mouse.move(8, 8)
        page.screenshot(path=output / "01-local-ai-answer.png", animations="disabled")

        panel.get_by_role("textbox", name="Review note").fill("Checked Dell Form 10-K Item 7 and consolidated revenue.")
        panel.get_by_role("button", name="Save review").click()
        expect(panel.get_by_text("Review note (", exact=False)).to_be_visible()
        reviewed = export()
        assert reviewed["status"] == "Confirmed"
        assert reviewed["review_note"].startswith("Checked Dell Form 10-K")
        (output / "reviewed-research-example.json").write_text(json.dumps(reviewed, indent=2, ensure_ascii=False), encoding="utf-8")
        panel.get_by_role("button", name="Rerun with saved evidence").click()
        expect(panel.get_by_text(f"Rerun of {live['id'][:12]}", exact=True)).to_be_visible(timeout=110000)
        replay = export()
        assert replay["parent_id"] == live["id"]
        assert replay["evidence_sha256"] == live["evidence_sha256"]
        assert replay["status"] == "Draft"
        page.screenshot(path=output / "02-repeatable-research-run.png", animations="disabled")

        run("What is Lenovo’s market share?", "Rules · evidence lookup")
        expect(panel.get_by_text("outside the research corpus", exact=False)).to_be_visible()
        blocked = export()
        assert blocked["status"] == "Blocked" and not blocked["citations"]
        expect(panel.get_by_role("radio", name="Confirmed", exact=True)).to_have_count(0)
        panel.get_by_role("textbox", name="Review note").fill("Market share evidence is out of scope.")
        panel.get_by_role("button", name="Save review").click()
        expect(panel.get_by_text("Review note (", exact=False)).to_be_visible()
        assert export()["status"] == "Rejected"
        page.screenshot(path=output / "03-rejected-out-of-scope.png", animations="disabled")

        run("How much free cash flow did Lenovo have in FY2026?", "Rules · evidence lookup")
        expect(panel.get_by_text("Free cash flow: USD 2.16 bn", exact=False)).to_be_visible()
        rules = export()
        assert rules["mode"] == "rules" and rules["model"] is None and rules["status"] == "Draft"

        # A fresh browser session must be able to reopen the earlier confirmed result.
        isolated = browser.new_page(viewport={"width": 1440, "height": 1250})
        isolated.goto(url, wait_until="commit", timeout=20000)
        expect(isolated.get_by_role("tab", name="AI research", exact=True)).to_be_visible(timeout=30000)
        isolated.get_by_role("tab", name="AI research", exact=True).click()
        recent = isolated.get_by_role("tabpanel", name="AI research", exact=True)
        confirmed = recent.get_by_text("Confirmed · Generative AI", exact=False).first
        expect(confirmed).to_be_visible()
        confirmed.locator("xpath=ancestor::*[@data-testid='stHorizontalBlock'][1]").get_by_role("button", name="Open").click()
        expect(recent.get_by_text("Checked Dell Form 10-K Item 7", exact=False)).to_be_visible()
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8501/")
    parser.add_argument("--chromium-path")
    parser.add_argument("--output", type=Path, default=Path("docs/phase-2"))
    settings = parser.parse_args()
    settings.output.mkdir(parents=True, exist_ok=True)
    verify(settings.url, settings.chromium_path, settings.output)
    print("Browser PASS: live local AI, citations, persistent review, evidence replay, blocked/rejected input, rule analysis, JSON export.")
