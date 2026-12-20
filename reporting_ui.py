"""Executive report authoring and review controls."""
import json

import pandas as pd
import streamlit as st

from demo_session import demo_enabled, session_database
from report_export import citation, pages_for, pdf_bytes, pptx_bytes
from reporting import ReportStore, THEMES, build_report
from research import load_disclosures


@st.cache_data(show_spinner=False, max_entries=8)
def export_report(report):
    return pdf_bytes(report), pptx_bytes(report)


def render_reporting(history, current, segments, sources, metric_key):
    st.header("Executive Reporting")
    st.caption("Companies, issuer fiscal year, and financial metric follow the filters above.")
    demo = demo_enabled()
    store = ReportStore(session_database())
    saved = {run["id"]: run for run in store.recent(50)
             if run["status"] == "Confirmed" and run["mode"] == "local" and run["takeaway"]}
    with st.form("executive-report-create"):
        a, b, c = st.columns(3)
        focus = a.selectbox("Focus issuer", current.company.tolist())
        theme = b.selectbox("Research theme", list(THEMES), format_func=lambda key: THEMES[key][0])
        modes = {"off": "Evidence & calculations"}
        if not demo:
            modes["local"] = "Generate local Qwen inference"
        if saved:
            modes["saved"] = "Reuse a confirmed research run"
        mode = c.selectbox("Strategic analysis", list(modes), format_func=modes.get)
        saved_id = st.selectbox("Confirmed AI run (for reuse)", list(saved),
                                format_func=lambda key: f"{saved[key]['question']} · {key[:8]}") if saved else None
        if st.form_submit_button("Generate executive report", type="primary"):
            with st.spinner("Building the cited report snapshot…"):
                try:
                    report = build_report(history, current, segments, sources, load_disclosures(), focus, metric_key,
                                          theme, mode, saved.get(saved_id) if mode == "saved" else None)
                    st.session_state["active_report"] = store.save_report(report)
                except ValueError as error:
                    st.error(str(error))

    records = {record["id"]: record for record in store.report_history()}
    if not records:
        st.info("Generate a report to review and export it.")
        return
    active = st.session_state.get("active_report", next(iter(records)))
    ids = list(records)
    selected = st.selectbox("Open saved executive report", ids, index=ids.index(active) if active in records else 0,
                            key=f"executive-history-{active}", format_func=lambda key:
                            f"{records[key]['focus']} · FY{records[key]['fy']} · {records[key]['status']} · {key[:8]}")
    report = store.get_report(selected)
    snapshot = report["snapshot"]
    st.write(f"Report status: **{report['status']}** · Snapshot `{report['snapshot_sha256'][:16]}`")
    if report["review_note"]:
        st.write(f"Review note: {report['review_note']}")
    ai = snapshot["ai"]
    if ai:
        if ai["takeaway"]:
            title = {
                "Draft": "AI inference for review",
                "Confirmed": "Reviewed AI inference",
                "Rejected": "Rejected AI inference · audit only",
            }[report["status"]]
            st.subheader(title)
            st.text(ai["takeaway"])
        for issue in ai["issues"]:
            st.warning(issue)
    if report["status"] == "Draft":
        with st.form(f"executive-review-{selected}"):
            decision = st.radio("Report review decision", ["Confirmed", "Rejected"], horizontal=True)
            note = st.text_input("Report review note", max_chars=500)
            if st.form_submit_button("Save report review"):
                try:
                    store.review_report(selected, decision, note)
                    st.session_state["active_report"] = selected
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
        st.caption("Draft exports omit AI inference. Confirm the review to include a validated inference.")
    documents_available = False
    if report["status"] != "Rejected":
        try:
            pdf, pptx = export_report(report)
            documents_available = True
            a, b = st.columns(2)
            a.download_button("Download executive PDF", pdf, f"techscope-{selected[:8]}.pdf", "application/pdf", on_click="ignore")
            b.download_button("Download editable PowerPoint", pptx, f"techscope-{selected[:8]}.pptx",
                              "application/vnd.openxmlformats-officedocument.presentationml.presentation", on_click="ignore")
        except (ValueError, OSError) as error:
            st.error(f"Unable to render report: {error}")
    audit = {**report, "document_export_available": documents_available,
             "ai_in_documents": documents_available and report["status"] == "Confirmed"
             and bool(ai and ai["takeaway"] and not ai["issues"])}
    st.download_button("Download report audit JSON", json.dumps(audit, indent=2, ensure_ascii=False),
                       f"techscope-{selected[:8]}-audit.json", "application/json", on_click="ignore")
    if not documents_available and report["status"] != "Rejected":
        return
    try:
        preview = list(pages_for(report))
    except ValueError as error:
        st.warning(f"Unable to preview report: {error}")
        return
    with st.expander("Preview report and citations"):
        for page in preview:
            st.subheader(page["title"])
            st.caption(page["section"])
            if spec := page["chart"]:
                name = f"{spec['label']} ({spec['unit']})"
                st.bar_chart(pd.DataFrame({name: spec["values"]}, index=spec["categories"]),
                             color="#14616A", height=235)
            for row in page["entries"]:
                if row.get("url"):
                    st.markdown(f"[{row['kind']} {row['text']}]({row['url']})")
                else:
                    st.write(f"{row['kind']} | {row['text']} {citation(row['refs'])}")
            if page["table"]:
                st.table([dict(zip(page["table"]["headers"], row, strict=True)) for row in page["table"]["rows"]])
