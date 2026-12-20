# TechScope AI

**Technology competitive intelligence and strategy research**

[简体中文](README.zh-CN.md) · [Windows setup](WINDOWS_GUIDE.md) · [Portfolio](docs/portfolio/README.md) · [Data and methods](DATA_SOURCES.md)

TechScope AI helps strategy and finance teams investigate why growth and profitability diverge across Lenovo, Dell and HP Inc. It combines reported financials, reconciled segment analysis and traceable management disclosures, then produces research notes and editable executive materials.

![Executive Dashboard with FY2026 peer comparison](docs/portfolio/screenshots/01-executive-dashboard.png)

## What you can do

| Workspace | Use |
| --- | --- |
| Executive Dashboard | Compare 10 group metrics across three issuer fiscal years. Inspect the underlying values, formulas and filing links. |
| Competitive Benchmarking | Explore native business segments, changes and margin comparability. |
| Research Workflow | Review calculation checks and changes, then download a rules-based research brief. |
| Sources & Methodology | Trace financial inputs to official filings and review period, currency, definition and coverage caveats. |
| AI Research | Use deterministic evidence retrieval or optionally run local Qwen. Inspect citations, record review decisions and replay saved evidence. |
| Executive Reporting | Generate a cited PDF, a native editable PowerPoint and audit JSON from the same report snapshot. |

**Example** · Lenovo FY2026 revenue grew 20.26%, versus 18.80% for Dell and 9.46% for HP Inc. Lenovo’s 3.93% operating margin was the lowest in this sample. A segment growth bridge quantifies contributions and consolidation differences, while a peer margin bridge identifies the arithmetic contribution of gross margin and net operating expense burden. Different fiscal periods, portfolios and cost scopes limit causal comparisons. [Lenovo case](docs/portfolio/CASES.md) · [PDF](output/pdf/techscope-lenovo-fy2026.pdf) · [Editable PPTX](output/pptx/techscope-lenovo-fy2026.pptx)

## Run locally

**Windows x64 / Python 3.12.** Extract the entire ZIP. Run `setup_windows.bat`, then `start_windows.bat` and open the loopback URL shown in the console. For optional local inference, use `setup_qwen_windows.bat` once, followed by `start_all_windows.bat`. A v0.4.0 installation can retain its existing Python environment, model and history. [Windows installation and maintenance](WINDOWS_GUIDE.md) · [Upgrade from v0.4.0](WINDOWS_UPGRADE_GUIDE.md)

**Linux / macOS.**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

The core workflow runs without a model or API key. Local inference uses Qwen2.5-1.5B-Instruct GGUF served by llama.cpp on loopback port 8089. [Local model and sources refresh](docs/PHASE_2_OPERATIONS.md)

## How it works

1. **Source:** issuer financial tables feed versioned CSVs. An extraction script locates short evidence passages in registered official filings.
2. **Calculate:** Python and pandas validate period and source mappings, derive ratios, and reconcile segment movement. Plotly renders comparisons.
3. **Research:** issuer, year and topic scope the evidence. A rule selects facts and calculations. Optional Qwen proposes a short cited inference. Citation, scope and format checks precede analyst review.
4. **Preserve:** SQLite stores local research and report snapshots, results and reviewer decisions. Existing snapshots can be replayed without changing the saved evidence.
5. **Export:** ReportLab and python-pptx render one snapshot as PDF and native editable PowerPoint. Review status controls the inclusion of generated inference.

[System architecture and workflow diagrams](docs/portfolio/ARCHITECTURE.md)

## Data scope and interpretation

- Financial coverage is annual, FY2024–FY2026. FY labels are issuer-specific and fiscal end dates are visible. Segment definitions, FX and accounting treatments differ.
- Structured management passages are limited to selected FY2026 topics. Product positioning, pipeline and post-year-end events have different evidentiary weight.
- N/A indicates missing or unusable inputs. NM marks ratios where the denominator or extreme result makes interpretation misleading. Raw values remain in the audit data.
- The sample supports strategic research and follow-up questions. It provides no market-share series, quarterly coverage, live feeds or forecast.
- Local model output requires a human source check. Citation checks do not prove semantic correctness. [Source catalog and formulas](DATA_SOURCES.md)

## Verify and reproduce

```bash
python -m unittest discover -s tests -v
python -m pip check
python -m tests.verify_export_matrix
python evaluate_workflows.py --rounds 3 --output .research/efficiency-retest.csv
```

Use the virtual environment interpreter. The rendered sign regression requires LibreOffice (`soffice`) and Poppler (`pdftotext`); it is skipped when those tools are absent. The Playwright browser scripts under `tests/` exercise filters, research review and report export against a running app. Two scripts also require the optional local model. [Final acceptance](FINAL_ACCEPTANCE_REPORT.md)

## Demo and release

Run with `TECHSCOPE_PUBLIC_DEMO=1` to enable live rules mode, session-scoped temporary history and a clearly marked saved Dell model example. Public hosting is pending approval. The static portfolio fallback requires no Python installation. [Hosting decision and setup](docs/release/ONLINE_DEMO.md) · [GitHub preparation](docs/release/GITHUB_RELEASE.md)

Project license selection is pending. Third-party dependencies, model assets and official disclosures retain their respective terms. [License and asset review](docs/release/THIRD_PARTY.md) · [Changelog](CHANGELOG.md)
