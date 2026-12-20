"""Exercise the running Streamlit app in Chromium and capture acceptance evidence."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def verify_site(url, chromium_path, evidence):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chromium_path)
        page = browser.new_page(viewport={"width": 1440, "height": 1250}, accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(12000)
        page.goto(url, wait_until="commit", timeout=20000)
        metric_value = page.get_by_test_id("stMetricValue")
        selectboxes = page.get_by_role("combobox")

        def choose(index, label):
            selectboxes.nth(index).click()
            page.get_by_role("option", name=label, exact=True).click()

        def screenshot(name, height=1250):
            page.set_viewport_size({"width": 1440, "height": height})
            page.screenshot(path=evidence / f"{name}.png", animations="disabled")

        def download_brief():
            with page.expect_download() as event:
                page.get_by_role("button", name="Download research brief").click()
            return event.value.suggested_filename, event.value.path().read_text(encoding="utf-8")

        expect(page.get_by_role("heading", name="Revenue growth · FY2026", exact=True)).to_be_visible(timeout=30000)
        expect(metric_value.get_by_text("20.26%", exact=True)).to_be_visible()
        dashboard = page.get_by_role("tabpanel", name="Executive dashboard")
        charts = dashboard.locator(".js-plotly-plot")
        expect(charts).to_have_count(2, timeout=20000)
        point = charts.nth(0).locator(".scatterlayer .points .point").first
        expect(point).to_be_visible()
        point.hover(force=True)
        expect(charts.nth(0).locator(".hovertext").first).to_be_visible()
        bar = charts.nth(1).locator(".barlayer path").first
        expect(bar).to_be_visible()
        bar.hover(force=True)
        expect(charts.nth(1).locator(".hovertext").first).to_be_visible()
        page.mouse.move(10, 10)
        screenshot("01-executive-dashboard")

        page.get_by_role("tab", name="Competitive benchmarking", exact=True).click()
        expect(page.get_by_role("heading", name="Business segment performance · FY2026", exact=True)).to_be_visible()
        expect(page.get_by_role("link", name="Segment note", exact=True)).to_have_count(3)
        benchmark = page.get_by_role("tabpanel", name="Competitive benchmarking")
        benchmark_charts = benchmark.locator(".js-plotly-plot")
        expect(benchmark_charts).to_have_count(3, timeout=20000)
        for chart in benchmark_charts.all():
            bar = chart.locator(".barlayer path").first
            expect(bar).to_be_visible()
        expect(page.get_by_text("N/A growth:", exact=False)).to_be_visible()
        screenshot("02-competitive-benchmarking", 1580)

        page.get_by_role("tab", name="Research workflow", exact=True).click()
        expect(metric_value.get_by_text("6 / 6", exact=True)).to_be_visible()
        page.get_by_text("Review the data checks").click()
        expect(page.get_by_text("Revenue less cost ties to gross profit", exact=False)).to_be_visible()
        page.wait_for_function("""() => {
            const panel = document.querySelector('[data-testid=stExpander] details[open]');
            const check = panel && [...panel.querySelectorAll('p')].at(-1);
            return check && check.getBoundingClientRect().bottom <= panel.getBoundingClientRect().bottom;
        }""")
        page.mouse.move(10, 10)
        screenshot("03-research-workflow", 1900)
        filename, draft = download_brief()
        assert filename == "techscope-fy2026-brief.md"
        assert "Draft for analyst review" in draft
        assert "Implications for Lenovo" in draft and "73.4m" in draft
        page.get_by_text("I checked the fiscal periods and citations in this brief.", exact=True).click()
        expect(page.get_by_role("checkbox")).to_be_checked()
        expect(page.get_by_text("Checklist confirmed by viewer", exact=False)).to_be_visible()
        _, approved = download_brief()
        assert "Checklist confirmed by viewer" in approved
        assert "Draft for analyst review" not in approved

        page.get_by_role("tab", name="Sources & methodology", exact=True).click()
        expect(page.get_by_role("link", name="Income statement", exact=True)).to_have_count(3)
        expect(page.get_by_role("link", name="Cash flow statement", exact=True)).to_have_count(3)
        expect(page.get_by_role("link", name="Segment note · HP Inc. FY2026 Form 10-K")).to_be_visible()
        assert "20260130.htm" in page.get_by_role("link", name="Income statement").nth(1).get_attribute("href")
        screenshot("04-sources-methodology", 1780)

        choose(1, "FY2025")
        page.get_by_role("tab", name="Competitive benchmarking", exact=True).click()
        expect(page.get_by_text("N/A margin:", exact=False)).to_be_visible()
        choose(1, "FY2024")
        expect(page.get_by_text("N/A growth:", exact=False)).to_have_count(3)

        page.get_by_role("tab", name="Executive dashboard", exact=True).click()
        for label in (
            "Revenue", "Gross profit", "Gross margin", "Operating profit",
            "Operating margin", "Net profit", "R&D expense", "R&D intensity",
            "Free cash flow", "Revenue growth",
        ):
            choose(2, label)
            expect(page.get_by_role("heading", name=f"{label} · FY2024", exact=True)).to_be_visible()
        choose(2, "Operating profit")
        expect(metric_value.get_by_text("5.41 bn", exact=True)).to_be_visible()
        page.get_by_text("View the inputs and formula for the selected metric").click()
        expect(page.get_by_role("link", name="Filing table")).to_have_count(3)
        assert "dell-20250131.htm" in page.get_by_role("link", name="Filing table").nth(1).get_attribute("href")

        company_filter = page.get_by_test_id("stMultiSelect")
        companies = company_filter.get_by_role("combobox")
        companies.press("Backspace")
        expect(dashboard.get_by_test_id("stMetric")).to_have_count(2)
        company_filter.get_by_role("button", name="Clear all").click()
        expect(page.get_by_text("Choose at least one company to begin.")).to_be_visible()
        companies.click()
        page.get_by_role("option", name="HP Inc.", exact=True).click()
        expect(dashboard.get_by_test_id("stMetric")).to_have_count(1)
        expect(metric_value.get_by_text("3.82 bn", exact=True)).to_be_visible()
        page.locator(".ts-masthead").click()
        page.get_by_role("tab", name="Research workflow", exact=True).click()
        expect(page.get_by_text("Draft for analyst review", exact=False)).to_be_visible()
        filename, selected = download_brief()
        assert filename == "techscope-fy2024-brief.md"
        assert "**HP Inc. (2024-10-31)**" in selected and "Dell (" not in selected
        assert not errors, errors

        page.set_viewport_size({"width": 1024, "height": 850})
        page.get_by_role("tab", name="Executive dashboard", exact=True).click()
        expect(page.get_by_role("heading", name="Operating profit · FY2024", exact=True)).to_be_visible()
        expect(selectboxes.nth(2)).to_be_visible()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8501/")
    parser.add_argument("--chromium-path")
    parser.add_argument("--evidence", type=Path, default=Path("docs/acceptance"))
    args = parser.parse_args()
    args.evidence.mkdir(parents=True, exist_ok=True)
    verify_site(args.url, args.chromium_path, args.evidence)
    print("Browser PASS: four tabs, all filter options, charts and hover, source links, N/A, review toggle and three Markdown downloads.")
