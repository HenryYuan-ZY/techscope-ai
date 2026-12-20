"""Build one attributable research snapshot for both executive formats."""
import json
from hashlib import sha256
from uuid import uuid4

import pandas as pd

from analysis import CAPITAL_BASIS, COMPANY_NOTES, METRICS, SEGMENT_BASIS, display_value, segment_changes
from research import ResearchStore, create_run, get_financial_card, narrative_card, source_reference, utc_now
from strategy import growth_bridge, margin_bridge

THEMES = {
    "growth": ("Growth drivers", "Test whether the disclosed demand drivers recur in the next filing."),
    "positioning": ("Competitive positioning", "Compare product mix and routes to market before drawing competitive conclusions."),
    "cash": ("Profitability and cash", "Request a margin bridge and reconcile investment definitions before comparing cash conversion."),
}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def build_report(history, current, segments, sources, disclosures, focus, key, theme, ai_mode="off", saved_run=None):
    companies = current.company.tolist()
    if focus not in companies or current.fy.nunique() != 1:
        raise ValueError("Select the focus company and exactly one fiscal year.")
    year = int(current.fy.iloc[0])
    history = history.loc[history.company.isin(companies) & history.fy.le(year)]
    metric = METRICS[key]
    pages, references, cards = [], [], {}
    focus_row = current.loc[current.company.eq(focus)].iloc[0]
    scale = 1000 if metric.unit == "USD bn" else 1

    def refs(items):
        ids = []
        for item in items:
            number = next((i for i, ref in enumerate(references, 1) if ref["url"] == item["url"]), None)
            if number is None:
                references.append(item)
                number = len(references)
            if number not in ids:
                ids.append(number)
        return ids

    def register(card):
        cards[card["id"]] = card
        return refs(card["references"])

    def entry(kind, text, sources=()):
        return {"kind": kind, "text": text, "refs": sorted(set(sources))}

    def page(section, title, entries=(), table=None, chart=None):
        pages.append({"section": section, "title": title, "entries": list(entries), "table": table, "chart": chart})

    def table(headers, values, identifiers):
        return {"headers": headers, "rows": values, "refs": sorted(set(identifiers))}

    def chart(label, unit, categories, values, identifiers):
        return {"label": label, "unit": unit, "categories": categories, "values": values,
                "refs": sorted(set(identifiers))}

    current_metric = register(get_financial_card(focus_row, key, sources))
    growth_ids = register(get_financial_card(focus_row, "revenue_growth", sources))
    margin_ids = register(get_financial_card(focus_row, "operating_margin", sources))
    fact_ids = register(get_financial_card(focus_row, "revenue", sources))
    metric_value = display_value(focus_row[key], metric.unit)
    if metric.unit == "USD bn":
        metric_value = f"USD {metric_value}"
    metric_title = f"{focus} | {metric.label} {metric_value}"
    initial = [
        entry(cards[f"{focus}-{year}-{key}"]["kind"], f"{metric.label} was {metric_value}.", current_metric),
        entry("Disclosed figure", f"The fiscal year ended {focus_row.period_end.date()}.", fact_ids),
        entry("Calculation", f"Revenue growth was {focus_row.revenue_growth:+.2f}% and operating margin was {focus_row.operating_margin:.2f}%.",
              growth_ids + margin_ids),
    ]
    narrative = [narrative_card(item) for item in disclosures if item["fy"] == year and item["company"] in companies]
    focus_narrative = [item for item in narrative if item["company"] == focus]
    if not focus_narrative:
        initial.append(entry("Evidence gap", "The indexed disclosures provide qualitative coverage for FY2026 only."))
    lenovo_case = focus == "Lenovo" and year == 2026
    peers = current.loc[current.company.ne(focus)]
    case_sources = growth_ids + margin_ids
    if lenovo_case and not peers.empty:
        differences = []
        for _, peer in peers.iterrows():
            case_sources += register(get_financial_card(peer, "revenue_growth", sources))
            case_sources += register(get_financial_card(peer, "operating_margin", sources))
            differences.append(f"{peer.company}: growth {focus_row.revenue_growth-peer.revenue_growth:+.2f} pp, "
                               f"operating margin {focus_row.operating_margin-peer.operating_margin:+.2f} pp")
        initial.append(entry("Calculation", "Lenovo minus selected peers | " + " | ".join(differences) + ".", case_sources))
        if (peers.revenue_growth.lt(focus_row.revenue_growth) & peers.operating_margin.gt(focus_row.operating_margin)).all():
            metric_title = "Lenovo led selected peers in growth and trailed on margin"
    page("Executive Summary", metric_title, initial)

    trend = history.loc[history.company.eq(focus) & history.fy.le(year)].sort_values("fy")
    trend_ids = [n for _, row in trend.iterrows() for n in register(get_financial_card(row, key, sources))]
    categories = [f"FY{n}" for n in trend.fy]
    values = [float(n) / scale for n in trend[key]]
    direction = "rose" if values[-1] > values[0] else "fell" if values[-1] < values[0] else "was unchanged"
    trend_title = f"{focus} {metric.label.lower()} {direction} over the period" if len(values) > 1 else f"{focus} {metric.label.lower()} in FY{year}"
    financial_note = CAPITAL_BASIS[focus] if key == "fcf" else metric.definition
    page("Financial Performance", trend_title, [entry("Method", financial_note, trend_ids)],
         chart=chart(metric.label, metric.unit, categories, values, trend_ids))

    peer_ids, peer_rows = [], []
    for _, row in current.iterrows():
        numbers = [n for m in dict.fromkeys((key, "revenue_growth", "operating_margin"))
                   for n in register(get_financial_card(row, m, sources))]
        peer_ids.extend(numbers)
        peer_rows.append([row.company, str(row.period_end.date()), display_value(row[key], metric.unit),
                          f"{row.revenue_growth:+.2f}%", f"{row.operating_margin:.2f}%"])
    peer_title = "Peer comparison requires another issuer"
    if len(companies) > 1:
        ranks = current.sort_values(key, ascending=False)
        leader = ranks.iloc[0]
        peer_title = (f"{leader.company} posted the highest {metric.label.lower()} in the sample"
                      if round(float(leader[key]) / scale, 2) != round(float(ranks.iloc[1][key]) / scale, 2)
                      else f"{metric.label} across {len(companies)} selected issuers")
    notes = [entry("Scope", "Issuer fiscal years end on different dates. Compare the selected metric alongside its period end.", peer_ids)]
    if key == "fcf":
        notes.append(entry("Method", "Capital investment definitions vary by company. See the methodology appendix.", peer_ids))
    page("Competitive Benchmarking", peer_title, notes, table(
        ["Issuer", "Period end", f"{metric.label} ({metric.unit})", "Revenue YoY", "Operating margin"], peer_rows, peer_ids),
         chart(metric.label, metric.unit, companies, [float(n) / scale for n in current[key]], peer_ids) if len(companies) > 1 else None)

    segment_quality, peer_segments = [], []
    focus_segment_refs = []
    for _, row in current.iterrows():
        view = segment_changes(segments, current.loc[current.company.eq(row.company)]).sort_values("revenue", ascending=False)
        ids = refs([source_reference(sources, row.segment_source_id, "segments")])
        prior = history.loc[history.company.eq(row.company) & history.fy.eq(year - 1)]
        if not prior.empty:
            ids += refs([source_reference(sources, prior.iloc[0].segment_source_id, "segments")])
        rows = [[item.segment, f"{item.revenue/1000:,.2f}", display_value(item.growth, "%", signed=True, status=item.growth_status),
                 f"{item.segment_profit/1000:,.2f}", display_value(item.margin, "%", status=item.margin_status)] for item in view.itertuples()]
        segment_table = table(["Disclosed segment", "Revenue (USD bn)", "Revenue YoY", "Result (USD bn)", "Margin"], rows, ids)
        notes = [entry("Basis", SEGMENT_BASIS[row.company], ids)]
        for item in view.itertuples():
            for ratio, denom in (("growth", item.revenue_prior), ("margin", item.revenue)):
                status = getattr(item, ratio + "_status")
                raw = getattr(item, ratio)
                if status != "OK":
                    segment_quality.append({"issuer": row.company, "segment": item.segment, "metric": ratio,
                                            "value_pct": None if pd.isna(raw) else float(raw),
                                            "base_usd_m": None if pd.isna(denom) else float(denom),
                                            "status": status, "reason": getattr(item, ratio + "_reason")})
                    if status == "NM" and ratio == "margin":
                        notes.append(entry("NM", f"{item.segment}: {item.margin_reason} Raw USD {item.segment_profit:,.0f}m result and USD {item.revenue:,.0f}m revenue retained.", ids))
        if row.company == focus:
            focus_segment_refs = ids
            headline = f"{view.iloc[0].segment} led segment revenue"
            if lenovo_case:
                by_segment = view.set_index("segment")
                isg = by_segment.loc["Infrastructure Solutions Group"]
                ssg = by_segment.loc["Solutions and Services Group"]
                headline = "ISG grew fastest while SSG earned the highest segment margin"
                notes.append(entry("Calculation", f"ISG revenue grew {isg.growth:.2f}% with a {isg.margin:.2f}% margin. SSG's margin was {ssg.margin:.2f}% on USD {ssg.revenue/1000:.2f}bn of revenue.", ids))
                notes.append(entry("Hypothesis", "Assess services attachment to AI infrastructure as a remedy for weak segment conversion.", ids))
            page("Business Segment Analysis", headline, notes, segment_table)
        else:
            peer_segments.append((row.company, notes, segment_table))

    bridge = growth_bridge(history, current, segments, focus)
    if bridge:
        known_names = {"Intelligent Devices Group": "IDG", "Client Solutions Group": "CSG",
                       "Infrastructure Solutions Group": "ISG", "Solutions and Services Group": "SSG",
                       "Corporate Investments": "Corporate", "Personal Systems": "Personal Systems"}
        major, amount = max(bridge, key=lambda item: item[1])
        bridge_refs = focus_segment_refs + growth_ids
        page("Revenue Growth Contribution", f"{known_names.get(major, major)} made the largest revenue contribution",
             [entry("Calculation", f"The largest change was USD {amount/1000:+.2f}bn. Components plus the reconciliation item sum to USD {sum(amount for _, amount in bridge)/1000:+.2f}bn of consolidated growth.", bridge_refs),
              entry("Method", "Changes are in reported dollars. The bridge does not identify price, volume or foreign-exchange effects.", bridge_refs)],
             chart=chart("Change in revenue", "USD bn", [known_names.get(name, name) for name, _ in bridge],
                         [amount/1000 for _, amount in bridge], bridge_refs))

    preferred = "strategy" if theme == "positioning" else "driver"
    all_cards = {item["id"]: item for item in narrative}
    summaries = {
        "L26-IDG": "Lenovo reported higher device-group revenue and highlighted premium and AI PCs. An AI PC price or margin bridge is unavailable.",
        "L26-QIRA": "Lenovo reported launching Qira in April 2026, after the fiscal year end.",
        "L26-PIPE": "Management reported strong AI server growth and disclosed a pipeline. Pipeline reflects prospective business.",
        "L26-HYBRID": "Lenovo positions Hybrid AI across private and public environments.",
        "L26-SSG": "Lenovo describes TruScale as spanning design, deployment and ongoing management.",
        "L26-AI": "Lenovo names Hybrid AI as a priority in its outlook.",
        "D26-ISG": "Dell attributes ISG growth primarily to AI-optimized server offerings.",
        "D26-PORTFOLIO": "Dell positions ISG around AI, analytics and multicloud workloads.",
        "D26-AI": "Dell began reporting AI-optimized servers separately in fiscal Q4.",
        "H26-AI": "HP describes AI PCs, workstations, intelligent print and workplace tools.",
        "H26-PS": "HP reported higher Personal Systems revenue, with higher selling prices partly offset by lower PC unit volume.",
    }
    choices = {"Lenovo": ["L26-IDG", "L26-QIRA", "L26-PIPE", "L26-SSG", "L26-HYBRID"],
               "Dell": ["D26-ISG", "D26-AI"], "HP Inc.": ["H26-PS", "H26-AI"]}
    selected = choices.get(focus, []) + [choices[company][-1] for company in companies if company != focus]
    technology = [entry("Management disclosure", summaries[id_key], register(all_cards[id_key]))
                  for id_key in selected if id_key in all_cards]
    if not technology:
        technology = [entry("Evidence gap", "Qualitative coverage is available for FY2026 only.")]
    page("Technology & Growth Drivers", "Portfolio disclosures show distinct routes to AI demand", technology)
    qualitative = [n for item in focus_narrative if item["topic"] == preferred for n in register(item)]
    risks = [entry("Risk to assess", "Differences in fiscal timing, foreign exchange and product mix limit peer comparisons.", case_sources)]
    if lenovo_case:
        if "L26-MIX" in all_cards:
            risks.append(entry("Management disclosure", "Lenovo attributed its year-on-year gross-margin decline to product mix and lower ISG profitability.", register(all_cards["L26-MIX"])))
        for _, peer in peers.iterrows():
            gross, expense, net = margin_bridge(focus_row, peer)
            ids = register(get_financial_card(focus_row, "gross_margin", sources)) + register(get_financial_card(peer, "gross_margin", sources))
            risks.append(entry("Calculation", f"Against {peer.company}, the {net:+.2f} pp operating margin difference equals {gross:+.2f} pp of gross margin less {expense:+.2f} pp of net operating expense burden.", ids))
        risks.append(entry("Unresolved cause", "The arithmetic and Lenovo's own commentary do not establish the causes of the cross-company margin gap.", case_sources))
    else:
        risks.append(entry("Evidence gap", "Margins do not identify the effect of price, volume or mix without product-level disclosures.", qualitative or case_sources))
    page("Strategic Risks and Opportunities", "Gross margin puts growth quality in focus", risks)

    ai = None
    if ai_mode == "local":
        eligible = [item for item in focus_narrative if item["topic"] == preferred]
        ai = create_run(f"What is the main {THEMES[theme][0].lower()} takeaway for {focus}? Use one short sentence.",
                        [focus], year, "local", eligible or focus_narrative)
    elif ai_mode == "saved":
        if not saved_run or saved_run.get("status") != "Confirmed" or saved_run.get("mode") != "local":
            raise ValueError("Select a confirmed local AI research run.")
        eligible = {item["id"]: item for item in saved_run["evidence"]
                    if item["company"] in companies and item["fy"] == year}
        if (not saved_run["citations"] or not set(saved_run["citations"]).issubset(eligible)
                or not any(eligible[key_id]["company"] == focus for key_id in saved_run["citations"])):
            raise ValueError("The research run citations must match the report scope and include its focus issuer.")
        ai = {**saved_run, "evidence": list(eligible.values())}
    implications = [entry("Strategic recommendation", THEMES[theme][1], qualitative or growth_ids + margin_ids)]
    if lenovo_case:
        implications = [
            entry("Strategic recommendation", "Use ISG margin and working capital alongside revenue when reviewing AI infrastructure growth.", focus_segment_refs),
            entry("Strategic recommendation", "Test SSG attachment to infrastructure deals using cohorts and renewal rates before scaling the offer.", focus_segment_refs + (register(all_cards["L26-SSG"]) if "L26-SSG" in all_cards else [])),
        ]
    if ai:
        if ai["takeaway"] and not ai["issues"]:
            ai_ids = [n for item in ai["evidence"] if item["id"] in ai["citations"] for n in register(item)]
            implications.append(entry("AI inference", ai["takeaway"], ai_ids))
        else:
            implications.append(entry("Evidence gap", "The selected AI mode produced no valid qualitative inference."))
    page("Strategic Implications", f"{focus} follow-up priorities for {THEMES[theme][0].lower()}", implications)

    followup = [entry("Finance", "Reconcile changes in gross margin to price, volume and mix in the next filing.", case_sources)]
    if lenovo_case:
        followup.extend([
            entry("Infrastructure", "Track pipeline-to-order and order-to-revenue conversion alongside ISG margin and inventory.", focus_segment_refs),
            entry("Devices and services", "Request AI PC mix, prices, service attachment and renewals before assessing Hybrid AI monetization.", qualitative or focus_segment_refs),
        ])
    else:
        followup.append(entry("Segment evidence", "Track segment revenue and operating results in the next filing; reconcile scope before benchmarking.", focus_segment_refs))
    page("Recommended Follow-up Research", "Three evidence checks define the next review" if lenovo_case else "The next filing can test growth quality", followup)
    for company, notes, composition in peer_segments:
        page("Appendix · Peer segments", f"{company} segment reporting basis", notes, composition)
    methodology = [
        entry("Metric", f"{metric.label} ({metric.unit}). {metric.definition}", current_metric),
        entry("Sources", "Bracketed numbers identify source links in the following appendix. Segment figures follow each issuer's filing scope."),
    ]
    page("Sources & Methodology", "Periods, definitions and filing links", methodology)
    notes = []
    for company in companies:
        row = current.loc[current.company.eq(company)].iloc[0]
        cash = f" {CAPITAL_BASIS[company]}" if key == "fcf" else ""
        ids = refs([source_reference(sources, row.source_id, "income")])
        if cash:
            ids += refs([source_reference(sources, row.source_id, "cash")])
        notes.append(entry(company, COMPANY_NOTES[company] + cash, ids))
    notes.append(entry("Ratio policy", "N/A: missing or zero denominators. NM: negative bases, bases below USD 10m or extreme segment ratios. Audit JSON retains raw figures and reasons."))
    page("Sources & Methodology", "Issuer scope and ratio conventions", notes)

    inputs = {"companies": companies, "focus": focus, "fy": year, "metric": key, "theme": theme, "ai_mode": ai_mode,
              "source_run": saved_run["id"] if ai_mode == "saved" else None}
    snapshot = {"pages": pages, "sources": references, "evidence": list(cards.values()), "ai": ai,
                "segment_ratio_quality": segment_quality, "financial_inputs": json.loads(history.to_json(orient="records", date_format="iso")),
                "segment_inputs": json.loads(segments.loc[segments.company.isin(companies) &
                                                          segments.fy.isin([year, year - 1])].to_json(orient="records"))}
    return {"id": uuid4().hex, "created_at": utc_now(), "inputs": inputs,
            "snapshot": snapshot, "snapshot_sha256": digest(snapshot)}


class ReportStore(ResearchStore):
    def __init__(self, path=None):
        super().__init__(path)
        with self.connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS executive_reports (
                id TEXT PRIMARY KEY, payload TEXT NOT NULL, status TEXT NOT NULL,
                review_note TEXT, reviewed_at TEXT
            )""")

    def save_report(self, report):
        with self.connect() as conn:
            conn.execute("INSERT INTO executive_reports (id, payload, status) VALUES (?, ?, 'Draft')",
                         (report["id"], json.dumps(report, ensure_ascii=False, allow_nan=False)))
        return report["id"]

    def get_report(self, report_id):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM executive_reports WHERE id = ?", (report_id,)).fetchone()
        if row is None:
            return None
        return {**json.loads(row["payload"]), "status": row["status"], "review_note": row["review_note"],
                "reviewed_at": row["reviewed_at"]}

    def report_history(self):
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM executive_reports ORDER BY rowid DESC LIMIT 30").fetchall()
        return [{"id": row["id"], "status": row["status"], **json.loads(row["payload"])["inputs"]} for row in rows]

    def review_report(self, report_id, status, note):
        if status not in {"Confirmed", "Rejected"} or not note.strip():
            raise ValueError("Select a review decision and enter a note.")
        with self.connect() as conn:
            result = conn.execute("""UPDATE executive_reports SET status=?, review_note=?, reviewed_at=?
                WHERE id=? AND status='Draft'""", (status, note.strip(), utc_now(), report_id))
            if result.rowcount != 1:
                raise ValueError("Only a draft report may be reviewed.")
