"""Run measured local tasks and leave human timing fields open for paired tests."""
import argparse
import csv
from io import BytesIO
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

from pypdf import PdfReader

from analysis import calculate, load_data, validate
from reporting import build_report
from report_export import pdf_bytes, pptx_bytes
from research import load_disclosures, question_evidence
from strategy import growth_bridge, margin_bridge


def benchmark(rounds):
    results = []

    def measure(task, run, operation, check, criterion):
        started = perf_counter()
        result = operation()
        elapsed = perf_counter() - started
        check(result)
        results.append({"task": task, "run": run, "system_seconds": f"{elapsed:.6f}",
                        "review_seconds": "", "manual_seconds": "", "quality": "PASS", "criterion": criterion})
        return result

    def require(condition):
        if not condition:
            raise AssertionError("The benchmark output did not meet its accuracy criterion.")

    for run in range(1, rounds + 1):
        def financial_snapshot():
            raw, segments, sources = load_data()
            return calculate(raw), segments, sources, validate(raw, segments, sources)
        financials, segments, sources, checks = measure(
            "Financial preparation and validation", run, financial_snapshot,
            lambda value: require(len(value[0]) == 9 and all(value[3].values())), "9 financial rows; all source/data checks pass")
        current = financials.query("fy == 2026")
        evidence = load_disclosures()
        measure("Competitive benchmarking", run, lambda: question_evidence(
            "Compare Lenovo and Dell operating margin FY2026.", current, sources, evidence, financials),
            lambda value: require({card["company"] for card in value[0]} == {"Lenovo", "Dell"} and
                                  all(card["references"] for card in value[0])), "Both issuers have sourced margin cards")

        def compare_drivers():
            peer, focus = [current.loc[current.company.eq(company)].iloc[0] for company in ("Dell", "Lenovo")]
            return margin_bridge(focus, peer), growth_bridge(financials, current, segments, "Lenovo")
        measure("Revenue and margin drivers", run, compare_drivers,
                lambda r: require(abs(sum(value for _, value in r[1]) - 13997.587) < .004 and r[0][2] < 0),
                "Lenovo revenue bridge ties and operating margin trails Dell")

        report = measure("Management PDF production", run, lambda: compose(financials, current, segments, sources, evidence),
                         lambda r: require(len(PdfReader(BytesIO(r[1])).pages) >= 8), "Sourced report has at least 8 pages")
        def verify_pptx(data):
            with ZipFile(BytesIO(data)) as archive:
                require(archive.testzip() is None and sum(name.endswith(".xlsx") for name in archive.namelist()) == 3)
        measure("Editable management PPTX export", run, lambda: pptx_bytes(report[0]), verify_pptx,
                "Valid package with three embedded chart workbooks")
    return results


def compose(financials, current, segments, sources, evidence):
    report = {**build_report(financials, current, segments, sources, evidence,
                            "Lenovo", "revenue_growth", "growth"), "status": "Draft"}
    return report, pdf_bytes(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=3, choices=range(1, 11))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = benchmark(args.rounds)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
