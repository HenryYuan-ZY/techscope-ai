"""Run from the project root with python -m tests.verify_export_matrix."""
from io import BytesIO
from itertools import product

from pptx import Presentation
from pypdf import PdfReader

from analysis import COMPANIES, FISCAL_YEARS, METRICS, calculate, load_data
from report_export import pdf_bytes, pptx_bytes
from reporting import THEMES, build_report
from research import load_disclosures


def verify_matrix():
    raw, segments, sources = load_data()
    history = calculate(raw)
    evidence = load_disclosures()
    count = 0
    for year, metric, theme, company, include_peers in product(
        FISCAL_YEARS, METRICS, THEMES, COMPANIES, (True, False)
    ):
        current = history.loc[history.fy.eq(year) & (history.company.eq(company) | include_peers)]
        snapshot = build_report(history, current, segments, sources, evidence, company, metric, theme)
        report = {**snapshot, "status": "Draft"}
        pdf = PdfReader(BytesIO(pdf_bytes(report)))
        slides = Presentation(BytesIO(pptx_bytes(report))).slides
        if len(pdf.pages) != len(slides) or len(slides) < 8:
            raise AssertionError((year, metric, theme, company, include_peers))
        count += 1
    print(f"{count} configurations generated and opened as both PDF and PPTX")


if __name__ == "__main__":
    verify_matrix()
