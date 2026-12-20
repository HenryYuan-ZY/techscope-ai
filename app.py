"""TechScope AI Streamlit application."""

import pandas as pd
import plotly.express as px
import streamlit as st

from analysis import (
    CAPITAL_BASIS, COMPANIES, COMPANY_NOTES, FISCAL_YEARS, GROWTH_ALERT, MARGIN_ALERT,
    METRICS, SEGMENT_BASIS, build_brief, calculate, display_value,
    load_data, segment_changes, validate,
)

from research_ui import render_research
from reporting_ui import render_reporting

COLORS = {"Lenovo": "#205ED6", "Dell": "#07847E", "HP Inc.": "#934AC3"}

st.set_page_config(page_title="TechScope AI", layout="wide", initial_sidebar_state="collapsed")
st.html("""
<style>
[data-testid="stMainBlockContainer"] {max-width: 1440px; padding: 2.65rem 3rem 3rem;}
.ts-masthead {background: #101f3a; border-radius: 12px; padding: 22px 28px; color: #fff;
  display: flex; justify-content: space-between; align-items: center; gap: 16px;}
.ts-masthead strong {font-size: 1.55rem; letter-spacing: -0.045em;}
.ts-masthead strong span {color: #9bbbff;}
.ts-masthead p {margin: 3px 0 0; font-size: .86rem; color: #d7e3ff;}
.ts-masthead aside {color: #d7e3ff; border-left: 1px solid #486082; padding-left: 18px; font-size: .8rem;}
[data-testid="stMetric"] {background: #f3f6fb; border: 1px solid #e0e8f5; border-radius: 10px;
  padding: 14px 16px; min-height: 92px;}
[data-testid="stMetricValue"] {font-size: 1.5rem; font-weight: 650;}
[data-testid="stTabs"] button {font-weight: 600;}
@media(max-width: 760px) {
  [data-testid="stMainBlockContainer"] {padding: 2.5rem 1rem 2rem;}
  .ts-masthead {padding: 16px;}
  .ts-masthead aside {display:none;}
}
</style>
<div class="ts-masthead">
  <div><strong>TechScope <span>AI</span></strong>
  <p>Technology competitive intelligence</p></div>
  <aside>Annual research coverage<br>FY2024–FY2026</aside>
</div>
""")


def money_column(label):
    return st.column_config.NumberColumn(label, format="%.3f")


def chart_style(fig, unit):
    fig.update_layout(
        height=300, margin=dict(l=8, r=8, t=10, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
        font=dict(color="#152540"), hoverlabel=dict(bgcolor="white"),
        plot_bgcolor="white", paper_bgcolor="white",
    )
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=unit, gridcolor="#e6edf6", zerolinecolor="#cbd8e9")
    return fig


raw, segments, sources = load_data()
checks = validate(raw, segments, sources)
if not all(checks.values()):
    st.error("The research snapshot failed validation. Check the data files before publishing.")
    st.write([label for label, passed in checks.items() if not passed])
    st.stop()
financials = calculate(raw)

filters = st.columns([2, 1, 1.25])
companies = filters[0].multiselect("Companies", COMPANIES, default=COMPANIES)
year = filters[1].selectbox("Issuer fiscal year", FISCAL_YEARS[::-1], format_func=lambda fy: f"FY{fy}")
metric_key = filters[2].selectbox("Metric", METRICS.keys(), index=1, format_func=lambda key: METRICS[key].label)
if not companies:
    st.info("Choose at least one company to begin.")
    st.stop()
metric = METRICS[metric_key]
history = financials[financials["company"].isin(companies) & financials["fy"].le(year)].copy()
history["FY"] = "FY" + history["fy"].astype(str)
history["chart_value"] = history[metric_key] / (1000 if metric.unit == "USD bn" else 1)
current = history[history["fy"].eq(year)].copy()

st.caption("Fiscal-year labels follow each issuer. Actual period ends are shown below. Amounts use reported USD.")
dashboard_tab, segment_tab, brief_tab, evidence_tab, ai_tab, report_tab = st.tabs(
    ["Executive dashboard", "Competitive benchmarking", "Research workflow", "Sources & methodology", "AI research", "Executive Reporting"]
)
with dashboard_tab:
    st.header(f"{metric.label} · FY{year}")
    for column, row in zip(st.columns(len(current)), current.itertuples()):
        column.metric(
            row.company, display_value(getattr(row, metric_key), metric.unit),
            help=f"Fiscal year ended {row.period_end.date()}",
        )
        column.caption(f"Period ended {row.period_end.date()}")
    if metric_key == "fcf":
        st.info("Capital investment is sourced from each issuer’s cash flow statement. Peer comparison is directional because the gross/net and asset scope differ.")
    chart_options = {
        "x": "FY", "y": "chart_value", "color": "company",
        "color_discrete_map": COLORS, "labels": {"company": "Company", "chart_value": metric.unit},
        "hover_data": {"period_end": "|%d %b %Y", "chart_value": ":.2f"},
    }
    trend, peers = st.columns([1.45, 1])
    with trend:
        st.subheader("Fiscal trend")
        trend_fig = px.line(history.sort_values("fy"), markers=True, **chart_options)
        trend_fig.update_traces(line_width=3, marker_size=8)
        st.plotly_chart(chart_style(trend_fig, metric.unit), width="stretch", config={"displayModeBar": False})
    with peers:
        st.subheader("Peer comparison")
        peer_options = {**chart_options, "x": "company"}
        peer_fig = px.bar(current, **peer_options)
        peer_fig.update_layout(showlegend=False)
        st.plotly_chart(chart_style(peer_fig, metric.unit), width="stretch", config={"displayModeBar": False})

    st.subheader("Financial scoreboard")
    scoreboard = current[["company", "period_end", *METRICS]].copy()
    scoreboard_columns = {
        "company": "Company",
        "period_end": st.column_config.DateColumn("Period end", format="YYYY-MM-DD"),
    }
    for key, spec in METRICS.items():
        if spec.unit == "USD bn":
            scoreboard[key] = scoreboard[key] / 1000
        display_format = "%.2f bn" if spec.unit == "USD bn" else "%.2f%%"
        scoreboard_columns[key] = st.column_config.NumberColumn(spec.label, format=display_format)
    st.dataframe(scoreboard, hide_index=True, width="stretch", column_config=scoreboard_columns)
    with st.expander("View the inputs and formula for the selected metric"):
        st.write(metric.definition)
        inputs = {
            "revenue": ["revenue"], "revenue_growth": ["revenue", "prior_revenue"],
            "gross_profit": ["revenue", "cost_of_revenue"], "gross_margin": ["gross_profit", "revenue"],
            "operating_profit": ["operating_profit"], "operating_margin": ["operating_profit", "revenue"],
            "net_profit": ["net_profit"], "rd": ["rd"], "rd_intensity": ["rd", "revenue"],
            "fcf": ["operating_cash", "capital_investment"],
        }
        for row in current.itertuples():
            source = sources.loc[row.source_id]
            values = " · ".join(f"{key.replace('_', ' ').title()} {getattr(row, key):,.3f}m" for key in inputs[metric_key])
            extra = ""
            if metric_key == "revenue_growth":
                extra = f" · [Prior revenue]({sources.loc[row.prior_source_id, 'income_url']})"
            st.markdown(f"**{row.company}** · {values} · [Filing table]({source[f'{metric.source}_url']}){extra}")

with segment_tab:
    st.header(f"Business segment performance · FY{year}")
    st.caption("Segment scope and expense allocation vary by issuer. Use disclosed segment margins for within-issuer analysis.")
    view = segment_changes(segments, current)
    for row in current.itertuples():
        st.subheader(row.company)
        st.write(f"Period ended {row.period_end.date()}. {SEGMENT_BASIS[row.company]}")
        subset = view[view["company"].eq(row.company)]
        chart, detail = st.columns([1, 1.2])
        with chart:
            fig = px.bar(
                subset.assign(amount=subset["revenue"] / 1000), x="amount", y="segment",
                orientation="h", labels={"amount": "USD bn", "segment": "Segment"},
            )
            fig.update_traces(marker_color=COLORS[row.company], hovertemplate="%{y}<br>USD %{x:.2f}bn<extra></extra>")
            chart_style(fig, None)
            fig.update_layout(height=200, yaxis_title=None, xaxis_title="USD bn", showlegend=False)
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        with detail:
            table = subset[["segment", "revenue", "growth", "segment_profit", "margin"]].copy()
            table["growth"] = [display_value(value, "%", signed=True, status=status)
                               for value, status in zip(subset.growth, subset.growth_status, strict=True)]
            table["margin"] = [display_value(value, "%", status=status)
                               for value, status in zip(subset.margin, subset.margin_status, strict=True)]
            st.dataframe(table, hide_index=True, width="stretch", column_config={
                "segment": "Segment", "revenue": money_column("Revenue · USD m"),
                "growth": "YoY", "segment_profit": money_column("Segment result · USD m"), "margin": "Margin",
            })
            if subset["growth_status"].eq("N/A").any():
                st.caption("N/A growth: the prior-year segment base is missing or zero.")
            if subset["margin_status"].eq("N/A").any():
                st.caption("N/A margin: current segment revenue is missing or zero.")
            for item in subset.itertuples():
                for label, status, reason in (("Revenue YoY", item.growth_status, item.growth_reason),
                                              ("Margin", item.margin_status, item.margin_reason)):
                    if status == "NM":
                        st.caption(f"{item.segment} · {label} is NM (not meaningful). {reason}")
            if row.company == "HP Inc.":
                st.caption("Segment history reflects the FY2026 Print-as-a-Service realignment.")
            bridge_label = {"Lenovo": "Eliminations", "Dell": "Corporate and other", "HP Inc.": "Other"}[row.company]
            st.markdown(
                f"{bridge_label} {row.segment_bridge:+,.3f}m reconciles segment revenue to group revenue. "
                f"[Segment note]({sources.loc[row.segment_source_id, 'segments_url']})"
            )

with brief_tab:
    st.header("Research workflow")
    st.write("Official disclosures → reviewed inputs → reconciliation → peer screening → research brief")
    st.caption("Rule-based generation. Sources were transcribed from filings. Analyst sign-off applies to the current view.")
    columns = st.columns(2)
    columns[0].metric("Integrity checks passed", f"{sum(checks.values())} / {len(checks)}")
    columns[1].metric("Research universe", f"{len(current)} companies", help=f"Issuer FY{year}")
    st.write(f"Screening thresholds are {GROWTH_ALERT}% absolute revenue growth and {MARGIN_ALERT} percentage point absolute operating margin change.")
    with st.expander("Review the data checks"):
        for label in checks:
            st.write(f"✓ {label}")
    reviewed = st.checkbox(
        "I checked the fiscal periods and citations in this brief.",
        key=f"review_{year}_{metric_key}_{'_'.join(companies)}",
    )
    brief = build_brief(current, financials, segments, sources, metric_key, reviewed)
    st.download_button("Download research brief", brief, f"techscope-fy{year}-brief.md", "text/markdown", on_click="ignore")
    st.markdown(brief)

with evidence_tab:
    st.header("Sources & methodology")
    from research import load_disclosures
    recent_disclosure = max(item["published"] for item in load_disclosures() if item.get("published"))
    st.caption(f"Latest indexed disclosure published {recent_disclosure}. Source coverage is a curated annual snapshot.")
    for row in current.itertuples():
        source = sources.loc[row.source_id]
        segment_source = sources.loc[row.segment_source_id]
        st.subheader(row.company)
        st.write(f"Period ended {row.period_end.date()}. {COMPANY_NOTES[row.company]}")
        st.markdown(
            f"**{source['title']}** · [Income statement]({source['income_url']}) · "
            f"[Cash flow statement]({source['cash_url']})"
        )
        st.caption(source["locator"])
        st.markdown(f"[Segment note · {segment_source['title']}]({segment_source['segments_url']})")
        st.markdown(f"- Capital investment basis: {CAPITAL_BASIS[row.company]}")
        if row.prior_source_id != row.source_id:
            prior = sources.loc[row.prior_source_id]
            st.markdown(f"- [Prior-year revenue · {prior['title']}]({prior['income_url']})")
    st.subheader("Metric definitions")
    st.dataframe(pd.DataFrame(
        [{"Metric": spec.label, "Display unit": spec.unit, "Definition": spec.definition} for spec in METRICS.values()]
    ), hide_index=True, width="stretch")


with ai_tab:
    render_research(current, sources, history)

with report_tab:
    render_reporting(history, current, segments, sources, metric_key)
