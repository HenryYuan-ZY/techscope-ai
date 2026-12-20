"""Streamlit controls for the research, evidence and review workflow."""

import json
import os
from demo_session import demo_enabled, session_database

import streamlit as st
from local_services import model_ready

from research import (
    MODES, TOPICS, ResearchStore, create_run, load_disclosures,
    question_evidence, structured_evidence,
)


def evidence_cards(cards):
    for card in cards:
        st.markdown(f"**{card['company']} · FY{card['fy']} · {card['kind']}**")
        st.write(card["text"])
        for reference in card["references"]:
            st.markdown(f"[{reference['title']} · {reference['locator']}]({reference['url']})")
            if reference.get("published"):
                st.caption(f"Published {reference['published']} · {reference['claim_type']} · {reference['update_status']}")


def show_run(store, run):
    st.subheader("Answer and review")
    st.write(run["question"])
    model_label = f" · {run['model']}" if run["model"] else ""
    st.caption(f"{MODES[run['mode']]}{model_label} · {run['status']} · {run['created_at']}")
    st.caption(f"Run {run['id'][:12]} · Evidence snapshot {run['evidence_sha256'][:12]}")
    if "elapsed_seconds" in run:
        st.caption(f"Execution time {run['elapsed_seconds']:.2f}s")
    if run["parent_id"]:
        st.caption(f"Rerun of {run['parent_id'][:12]}")
    if run["caveat"]:
        st.info(run["caveat"])
    for issue in run["issues"]:
        st.warning(issue)
    if run.get("diagnostic_output"):
        with st.expander("Inspect blocked model output"):
            st.code(run["diagnostic_output"], language="json")
    if run["takeaway"]:
        st.markdown("**AI-generated inference**")
        st.text(run["takeaway"])
        st.caption("Check the reasoning against the cited evidence. Exact figures below come from the evidence cards.")
    cited = {item["id"]: item for item in run["evidence"]}
    if run["citations"]:
        st.markdown("**Cited evidence**")
        evidence_cards([cited[key] for key in run["citations"]])
    if run["review_note"]:
        st.write(f"Review note ({run['reviewed_at']}): {run['review_note']}")
    if run["status"] in {"Draft", "Blocked"}:
        with st.form(f"review-{run['id']}"):
            decision_options = ["Confirmed", "Rejected"] if run["status"] == "Draft" else ["Rejected"]
            decision = st.radio("Review decision", decision_options, horizontal=True)
            note = st.text_input("Review note", max_chars=500, placeholder="Record the source check or reason for rejection.")
            if st.form_submit_button("Save review"):
                try:
                    store.review(run["id"], decision, note)
                except ValueError as error:
                    st.error(str(error))
                else:
                    st.rerun()
    replay, export = st.columns(2)
    if replay.button("Rerun with saved evidence", key=f"rerun-{run['id']}"):
        caveat = run["caveat"]
        if not run["evidence"] and run["issues"]:
            caveat = run["issues"][0]
        with st.spinner("Running the saved research question…"):
            new = create_run(run["question"], run["companies"], run["fy"], run["mode"],
                             run["evidence"], caveat, run["id"])
            st.session_state["research_run"] = store.save(new)
        st.rerun()
    export.download_button(
        "Download run record", json.dumps(run, indent=2, ensure_ascii=False),
        f"techscope-run-{run['id'][:12]}.json", "application/json", on_click="ignore", key=f"export-{run['id']}",
    )


@st.cache_data(ttl=12, show_spinner=False)
def cached_model_status(port):
    return model_ready(port)


def render_research(current, sources, history=None):
    st.header("AI research")
    st.caption("Research the selected companies and issuer fiscal year. Financial trends cover FY2024–FY2026. FY2026 provides management excerpts and a Lenovo margin bridge.")
    disclosures = load_disclosures()
    port = os.environ.get("TECHSCOPE_MODEL_PORT", "8089")
    demo = demo_enabled()
    ready = not demo and port.isdecimal() and 1024 <= int(port) <= 65535 and cached_model_status(int(port))
    store = ResearchStore(session_database())
    if demo:
        st.caption("Hosted demo · Live rules only. Use public issuer questions. Runs stay in this browser session.")
        st.markdown("**Saved generative example · Dell FY2026** · Qwen2.5-1.5B · historical QA review")
        st.write("The saved inference attributes ISG growth to AI-optimized servers and CSG growth to commercial offerings.")
        st.markdown("[Dell Form 10-K · Item 7](https://www.sec.gov/Archives/edgar/data/1571996/000157199626000008/dell-20260130.htm)")
    else:
        st.caption("Local Qwen connected." if ready else "Local Qwen unavailable. Rules mode remains available.")
    companies = current["company"].tolist()
    year = int(current["fy"].iloc[0])
    st.markdown(f"**FY{year} · {' · '.join(companies)}**")

    with st.form("research-question"):
        question = st.text_area("Research question", max_chars=500, height=92,
                                placeholder="What drove Dell’s FY2026 revenue growth?")
        mode = "rules"
        if not demo:
            mode = st.radio("Analysis mode", list(MODES), format_func=MODES.get, horizontal=True)
            st.caption("Rules mode uses reported figures and excerpts. Generative mode requires the local Qwen service and produces a reviewable inference.")
        if st.form_submit_button("Run research", type="primary"):
            if not question.strip():
                st.warning("Enter a research question.")
            else:
                evidence, caveat = question_evidence(question, current, sources, disclosures, history)
                with st.spinner("Running research…"):
                    run = create_run(question.strip(), companies, year, mode, evidence, caveat)
                    st.session_state["research_run"] = store.save(run)

    latest = st.session_state.get("research_run")
    if latest and (run := store.get(latest)):
        with st.container(border=True):
            show_run(store, run)

    with st.expander("Structured analysis for the current selection"):
        cards = structured_evidence(current, sources, disclosures)
        for topic, label in TOPICS.items():
            st.subheader(label)
            matching = [item for item in cards if item["topic"] == topic]
            if matching:
                evidence_cards(matching)
            else:
                st.caption("No indexed management excerpt for this fiscal year.")
        st.caption("Management descriptions reflect issuer disclosures. The scope and timing of peers’ fiscal periods differ.")

    st.subheader("Run history")
    st.caption("Saved during this demo session." if demo else
               "Saved on this installation. Opening a prior run restores its recorded scope and evidence.")
    for saved in store.recent():
        label = f"{saved['created_at']} · FY{saved['fy']} · {saved['status']} · {MODES[saved['mode']]}"
        cols = st.columns([4, 1])
        cols[0].write(saved["question"])
        cols[0].caption(label)
        if cols[1].button("Open", key=f"open-{saved['id']}"):
            st.session_state["research_run"] = saved["id"]
            st.rerun()
