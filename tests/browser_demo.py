"""Check two independent visitor sessions against the hosted demo mode."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def verify(url, output):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path="/usr/bin/chromium")
        first = browser.new_page(accept_downloads=True, viewport={"width": 1440, "height": 1050})
        second = browser.new_page()
        for page in (first, second):
            page.goto(url, wait_until="commit")
            tab = page.get_by_role("tab", name="AI research", exact=True)
            expect(tab).to_be_visible(timeout=30000)
            tab.click()
        question = "What drove Dell revenue growth in FY2026?"
        first.get_by_role("textbox", name="Research question").fill(question)
        first.get_by_role("button", name="Run research", exact=True).click()
        expect(first.get_by_role("button", name="Open", exact=True)).to_have_count(1, timeout=25000)
        expect(first.get_by_text("Saved generative example", exact=False)).to_be_visible()
        expect(first.get_by_text("Hosted demo · Live rules only", exact=False)).to_be_visible()
        expect(second.get_by_role("button", name="Open", exact=True)).to_have_count(0)
        expect(first.get_by_role("radio", name="Generative AI", exact=False)).to_have_count(0)
        first.screenshot(path=output / "07-hosted-rules-demo.png", animations="disabled")
        first.get_by_role("tab", name="Executive Reporting", exact=True).click()
        first.get_by_role("button", name="Generate executive report").click()
        for label, magic in (("Download executive PDF", b"%PDF"),
                             ("Download editable PowerPoint", b"PK"),
                             ("Download report audit JSON", b"{")):
            button = first.get_by_role("button", name=label, exact=True)
            expect(button).to_be_visible(timeout=25000)
            with first.expect_download() as download:
                button.click()
            assert download.value.path().read_bytes().startswith(magic), label
        second.get_by_role("tab", name="Executive Reporting", exact=True).click()
        expect(second.get_by_text("Generate a report to review and export it.")).to_be_visible()
        browser.close()
    print("Hosted demo passed: session isolation, live rules, saved example and three report downloads.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8502/")
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    verify(options.url, options.output)
