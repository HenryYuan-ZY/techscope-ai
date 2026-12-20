"""Run with PYTHONPATH=. from the project root to rebuild the English one-pager."""
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from report_export import PDF_BODY, PDF_BOLD

WIDTH, HEIGHT = 595.28, 841.89
navy = HexColor("#142845")
ink = HexColor("#243D58")
blue = HexColor("#1D508F")
pale = HexColor("#EFF4FB")
muted = HexColor("#4F627B")
page = canvas.Canvas("output/pdf/techscope-one-pager.pdf", pagesize=(WIDTH, HEIGHT))
page.setTitle("TechScope AI | Project One-Pager")

def paragraph(text, x, y, width, size=11, color=ink, font=PDF_BODY, leading=None):
    style = ParagraphStyle("page", fontName=font, fontSize=size, leading=leading or (size + 4), textColor=color)
    content = Paragraph(text, style)
    _, height = content.wrap(width, HEIGHT)
    content.drawOn(page, x, y-height)
    return y-height

def section(label, text, x, top, width, size=10.5):
    y = paragraph(label, x, top, width, 10, blue, PDF_BOLD, 13)
    return paragraph(text, x, y-5, width, size)

page.setFillColor(navy)
page.rect(0, 658, WIDTH, 184, fill=1, stroke=0)
paragraph("STRATEGY RESEARCH PORTFOLIO    |    V1.0.0", 42, 806, 510, 10, HexColor("#BBD3F3"), PDF_BOLD)
paragraph("TechScope AI", 42, 781, 510, 42, white, PDF_BOLD, 49)
paragraph("Evidence-backed technology competitive intelligence", 42, 720, 510, 16, white, PDF_BOLD)
paragraph("An independent project for strategy, consulting and finance teams", 42, 696, 510, 11, HexColor("#BBD3F3"))
section("BUSINESS PROBLEM", "Strategy teams need to explain why growth and profitability differ across competitors while keeping every finding traceable to disclosures with different periods and segment definitions.", 42, 636, 511)
section("SOLUTION", "TechScope AI combines group and segment benchmarking with cited research, human review and editable executive outputs.", 42, 570, 511)
page.setFillColor(pale)
page.roundRect(42, 401, 511, 105, 8, fill=1, stroke=0)
paragraph("FEATURED CASE  /  LENOVO FY2026", 58, 490, 480, 10, blue, PDF_BOLD)
paragraph("20.26% revenue growth   /   3.93% operating margin", 58, 465, 480, 16, navy, PDF_BOLD)
paragraph("Growth led the three-company sample. Operating margin trailed both peers. IDG made the largest revenue contribution, while ISG growth and margin point to a separate conversion question.", 58, 438, 478, 9.5)
section("CORE CAPABILITIES", "Peer and segment dashboards, rules and local AI research, evidence snapshots and review.", 42, 381, 248)
section("TECHNOLOGY STACK", "Python, pandas, Streamlit, Plotly and SQLite. Optional Qwen and llama.cpp. ReportLab and python-pptx for document exports.", 306, 381, 247)
section("EVIDENCE WORKFLOW", "Read official filings, calculate controlled metrics, select cited evidence, review inference, preserve the snapshot and export.", 42, 304, 248)
section("KEY DELIVERABLES", "Working research app, sourced Lenovo PDF, editable PowerPoint, Dell AI review example and a reproducible Windows setup.", 306, 304, 247)
section("VALIDATED RESULTS", "34 automated checks passed. 540 reporting configurations generated and opened in both formats. Local Qwen and review were exercised end to end.", 42, 227, 248)
section("LIMITATIONS", "Annual FY2024-FY2026 coverage. Issuer periods and segment scopes differ. Management evidence is selective. Efficiency savings await a matched manual test.", 306, 227, 247)
page.setStrokeColor(HexColor("#D5E1EF"))
page.line(42, 120, 553, 120)
paragraph("GitHub and hosted demo  /  publication pending", 42, 105, 510, 10, navy, PDF_BOLD)
paragraph("Source basis: Lenovo FY2025/26 Annual Results Announcement, Dell FY2026 Form 10-K and HP FY2026 Form 10-K. Full source locations and definitions appear in the case report.", 42, 79, 510, 9, muted)
page.save()
