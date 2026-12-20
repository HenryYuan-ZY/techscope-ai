"""Load disclosed figures, reconcile them, and build a reproducible research brief."""

from dataclasses import dataclass
from math import isfinite
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
COMPANIES = ("Lenovo", "Dell", "HP Inc.")
FISCAL_YEARS = (2024, 2025, 2026)
SERIES = ["company", "fy"]
CAPITAL_BASIS = {
    "Lenovo": "Gross purchases of PP&E plus construction-in-progress and intangible asset payments.",
    "Dell": "Gross capital expenditures and capitalized software development costs.",
    "HP Inc.": "Cash flow line for investment in property, plant, equipment and purchased intangibles. The FY2025 filing labels the line net.",
}
SEGMENT_BASIS = {
    "Lenovo": "IDG includes PCs and other devices. Segment revenue includes intersegment sales.",
    "Dell": "CSG covers client devices and related offerings. ISG includes servers, networking and storage.",
    "HP Inc.": "Personal Systems covers PCs and related offerings. Printing is a distinct segment.",
}
COMPANY_NOTES = {
    "Lenovo": "HKFRS. Fiscal labels use the end year, so FY2026 corresponds to FY2025/26.",
    "Dell": "US GAAP. FY2024 uses revised figures in the FY2025 filing. FY2024–FY2026 had 52 weeks each. FY2023 had 53 weeks.",
    "HP Inc.": "US GAAP. The FY2026 segment note reflects the move of Print-as-a-Service from Corporate Investments to Printing and recasts both prior years. Consolidated figures were unaffected.",
}


@dataclass(frozen=True)
class Metric:
    label: str
    unit: str
    definition: str
    source: str = "income"


METRICS = {
    "revenue": Metric("Revenue", "USD bn", "Consolidated as-reported revenue."),
    "revenue_growth": Metric("Revenue growth", "%", "(Revenue ÷ prior-year revenue − 1) × 100. As reported, including any fiscal week or FX effects."),
    "gross_profit": Metric("Gross profit", "USD bn", "Consolidated revenue less reported cost of revenue."),
    "gross_margin": Metric("Gross margin", "%", "Gross profit ÷ revenue × 100."),
    "operating_profit": Metric("Operating profit", "USD bn", "Reported operating result, including issuer-specific charges and classifications."),
    "operating_margin": Metric("Operating margin", "%", "Operating profit ÷ revenue × 100."),
    "net_profit": Metric("Net profit", "USD bn", "Consolidated profit after tax, including non-controlling interests where applicable."),
    "rd": Metric("R&D expense", "USD bn", "Income statement R&D expense. Capitalized R&D and other innovation costs may be excluded."),
    "rd_intensity": Metric("R&D intensity", "%", "Income statement R&D expense ÷ revenue × 100."),
    "fcf": Metric("Free cash flow", "USD bn", "Operating cash flow less disclosed capital investment. Issuer line-item scope varies across peers.", "cash"),
}
REQUIRED = [
    "revenue", "cost_of_revenue", "gross_profit", "operating_profit",
    "net_profit", "rd", "operating_cash", "capital_investment", "segment_bridge",
    "prior_revenue",
]
GROWTH_ALERT = 10
MARGIN_ALERT = 1
SEGMENT_MIN_BASE_USD_M = 10
SEGMENT_EXTREME_PCT = 1000


def load_data(directory=DATA):
    financials = pd.read_csv(directory / "financials.csv", parse_dates=["period_end"])
    segments = pd.read_csv(directory / "segments.csv")
    sources = pd.read_csv(directory / "sources.csv").set_index("source_id", verify_integrity=True)
    return financials, segments, sources


def validate(financials, segments, sources):
    """Return named checks used by the UI and the command-line tests."""
    prior = financials.assign(fy=financials["fy"] + 1)
    paired = financials.merge(prior, on=SERIES, suffixes=("", "_previous"))
    indexed = financials.set_index(SERIES).sort_index()
    totals = segments.groupby(SERIES)["revenue"].sum(min_count=1).reindex(indexed.index)
    links = sources[["income_url", "cash_url", "segments_url"]].stack()
    return {
        "All company-year pairs are present and keys are unique": (
            not financials.duplicated(SERIES).any()
            and not segments.duplicated([*SERIES, "segment"]).any()
            and set(indexed.index) == {(company, year) for company in COMPANIES for year in FISCAL_YEARS}
            and set(segments.set_index(SERIES).index) == set(indexed.index)
        ),
        "Periods and denominators are valid": (
            financials["period_end"].dt.year.eq(financials["fy"]).all()
            and financials["revenue"].gt(0).all()
            and financials["prior_revenue"].gt(0).all()
            and financials["currency"].eq("USD").all()
        ),
        "Required values and source references are present": (
            financials[REQUIRED].map(isfinite).all().all()
            and segments[["revenue", "segment_profit"]].map(isfinite).all().all()
            and financials["source_id"].isin(sources.index).all()
            and financials["prior_source_id"].isin(sources.index).all()
            and financials["segment_source_id"].isin(sources.index).all()
            and len(links) == 3 * len(sources)
            and links.str.startswith("https://").all()
        ),
        "Revenue less cost ties to gross profit": (
            (financials["revenue"] - financials["cost_of_revenue"] - financials["gross_profit"]).abs().lt(0.001).all()
        ),
        "Disclosed segments plus bridge tie to revenue": (
            (totals + indexed["segment_bridge"] - indexed["revenue"]).abs().lt(0.001).all()
        ),
        "Overlapping prior-year revenue ties to the stored annual figure": (
            (paired["prior_revenue"] - paired["revenue_previous"]).abs().lt(0.001).all()
        ),
    }


def calculate(financials):
    output = financials.copy()
    revenue = output["revenue"].where(output["revenue"] > 0)
    prior = output["prior_revenue"].where(output["prior_revenue"] > 0)
    output["revenue_growth"] = (revenue / prior - 1) * 100
    output["gross_margin"] = output["gross_profit"] / revenue * 100
    output["operating_margin"] = output["operating_profit"] / revenue * 100
    output["rd_intensity"] = output["rd"] / revenue * 100
    output["fcf"] = output["operating_cash"] - output["capital_investment"]
    return output


def segment_changes(segments, current):
    prior = segments.assign(fy=segments["fy"] + 1)
    view = current[SERIES].merge(segments, on=SERIES)
    view = view.merge(prior, on=SERIES + ["segment"], how="left", suffixes=("", "_prior"))
    view["growth"] = (view["revenue"] / view["revenue_prior"].where(view["revenue_prior"] > 0) - 1) * 100
    view["margin"] = view["segment_profit"] / view["revenue"].where(view["revenue"] > 0) * 100
    for metric, base in (("growth", "revenue_prior"), ("margin", "revenue")):
        assessed = [ratio_quality(value, denominator) for value, denominator in zip(view[metric], view[base], strict=True)]
        view[f"{metric}_status"] = [result[0] for result in assessed]
        view[f"{metric}_reason"] = [result[1] for result in assessed]
    return view


def ratio_quality(value, denominator):
    """Classify a segment ratio without changing the unrounded calculation."""
    if pd.isna(denominator) or not isfinite(denominator):
        return "N/A", "The denominator is unavailable."
    if denominator == 0:
        return "N/A", "The denominator is zero."
    if denominator < 0:
        return "NM", "The denominator is negative."
    if pd.isna(value) or not isfinite(value):
        return "N/A", "The ratio could not be calculated."
    if denominator < SEGMENT_MIN_BASE_USD_M:
        return "NM", f"The segment revenue base is below USD {SEGMENT_MIN_BASE_USD_M}m."
    if abs(value) >= SEGMENT_EXTREME_PCT:
        return "NM", f"The absolute ratio is at least {SEGMENT_EXTREME_PCT:,}%."
    return "OK", ""


def display_value(value, unit, signed=False, status="OK"):
    if status in {"N/A", "NM"}:
        return status
    if pd.isna(value):
        return "N/A"
    sign = "+" if signed else ""
    if unit == "USD bn":
        return f"{value / 1000:{sign},.2f} bn"
    return f"{value:{sign}.2f}{unit}" if unit == "%" else f"{value:{sign}.2f} {unit}"


def source_link(sources, source_id, section):
    source = sources.loc[source_id]
    return f"[{source_id} · {section}]({source[f'{section}_url']})"


def build_brief(current, all_financials, segments, sources, metric_key, reviewed):
    metric = METRICS[metric_key]
    observed = segment_changes(segments, current)
    year = int(current["fy"].iloc[0])
    review = "Checklist confirmed by viewer" if reviewed else "Draft for analyst review"
    lines = [
        f"# Peer research brief · FY{year}", "",
        f"**Rule-based analysis · {review}**", "",
        "## Executive summary", "",
        f"Selected measure: **{metric.label}**. Fiscal labels use issuer reporting conventions. "
        "Actual period ends are listed below.", "",
    ]
    if len(current) > 1:
        growth_leader = current.loc[current["revenue_growth"].idxmax()]
        income = source_link(sources, growth_leader["source_id"], "income")
        prior = ""
        if growth_leader["prior_source_id"] != growth_leader["source_id"]:
            prior = " " + source_link(sources, growth_leader["prior_source_id"], "income")
        lines.extend([
            f"**Calculation.** {growth_leader['company']} recorded the highest reported revenue growth "
            f"among the selected companies ({growth_leader['revenue_growth']:+.2f}%) {income}{prior}.", "",
        ])
    lines.extend(["## Reported facts and calculations", ""])
    for row in current.itertuples():
        income = source_link(sources, row.source_id, "income")
        prior = ""
        if row.prior_source_id != row.source_id:
            prior = " " + source_link(sources, row.prior_source_id, "income")
        description = (
            f"- **{row.company} ({row.period_end.date()})** · Fact: consolidated revenue USD "
            f"{display_value(row.revenue, 'USD bn')}. Calculation: revenue growth "
            f"{display_value(row.revenue_growth, '%', signed=True)} {income}{prior}."
        )
        if metric_key not in {"revenue", "revenue_growth"}:
            selected_source = source_link(sources, row.source_id, metric.source)
            basis = "Fact" if metric_key in {"gross_profit", "operating_profit", "net_profit", "rd"} else "Calculation"
            amount = display_value(getattr(row, metric_key), metric.unit)
            currency = "USD " if metric.unit == "USD bn" else ""
            description += f" {basis}: {metric.label} {currency}{amount} {selected_source}."
        lines.append(description)
    lines.extend(["", "## Segment observations", ""])
    for row in current.itertuples():
        subset = observed[observed["company"].eq(row.company)].dropna(subset=["revenue_prior"])
        if subset.empty:
            lines.append(f"- **{row.company}** — N/A for segment growth. No prior-year segment observation in the sample.")
            continue
        dollar_change = subset["revenue"] - subset["revenue_prior"]
        segment = subset.loc[dollar_change.abs().idxmax()]
        citation = source_link(sources, row.segment_source_id, "segments")
        previous = all_financials[(all_financials["company"] == row.company) & (all_financials["fy"] == row.fy - 1)]
        previous_source_id = previous.iloc[0]["segment_source_id"]
        if previous_source_id != row.segment_source_id:
            citation += f" {source_link(sources, previous_source_id, 'segments')}"
        lines.append(
            f"- **{row.company}** — Calculation: largest absolute revenue movement among tracked "
            f"segments was **{segment['segment']}**, USD "
            f"{display_value(dollar_change.loc[segment.name], 'USD bn', signed=True)} {citation}."
        )
        turnarounds = subset[subset["segment_profit_prior"].lt(0) & subset["segment_profit"].gt(0)]
        for result in turnarounds.itertuples():
            lines.append(
                f"- **{row.company}** — Fact: {result.segment} moved from a segment loss of USD "
                f"{abs(result.segment_profit_prior):,.1f}m to a segment profit of USD "
                f"{result.segment_profit:,.1f}m {citation}."
            )
    lines.extend(["", "## Review flags", ""])
    flags = []
    for row in current.itertuples():
        if abs(row.revenue_growth) >= GROWTH_ALERT:
            prior = source_link(sources, row.prior_source_id, "income")
            income = source_link(sources, row.source_id, "income")
            flags.append(f"- **{row.company}** revenue moved {row.revenue_growth:+.2f}% YoY. Check the filing's segment and currency discussion {income} {prior}.")
        prior_rows = all_financials[(all_financials["company"] == row.company) & (all_financials["fy"] == row.fy - 1)]
        if not prior_rows.empty:
            previous = prior_rows.iloc[0]
            movement = row.operating_margin - previous["operating_margin"]
            if abs(movement) >= MARGIN_ALERT:
                income = source_link(sources, row.source_id, "income")
                prior = source_link(sources, previous["source_id"], "income")
                flags.append(f"- **{row.company}** operating margin moved {movement:+.2f} pp. Check which operating costs contributed {income} {prior}.")
    lines.extend(flags or ["- No observations crossed the configured thresholds in this view."])
    lines.extend([
        "", "## Hypothesis and analyst next step", "",
        "- **Hypothesis to test.** Revenue changes in the device segments could reflect volume, selling prices or product mix. Aggregate segment revenue leaves those drivers unresolved.",
        "- **Implications for Lenovo.** Build a PC-specific volume, price and mix bridge with period-aligned shipment and product data before attributing performance to share gains.",
        "", "## Method", "",
        f"- {metric.definition}",
        f"- Flags use absolute YoY revenue growth ≥ {GROWTH_ALERT}% or an operating margin change ≥ {MARGIN_ALERT} pp. Prior margin is required.",
        "- Segment definitions and corporate adjustments vary. Group comparisons use reported USD and issuer fiscal windows.",
    ])
    if metric_key == "fcf":
        lines.extend(f"- **{company}** {CAPITAL_BASIS[company]}" for company in current["company"])
    return "\n".join(lines) + "\n"
