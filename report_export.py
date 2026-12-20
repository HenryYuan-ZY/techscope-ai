"""Render the same report snapshot as a PDF and native PowerPoint."""
from io import BytesIO
from math import ceil
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt
import reportlab
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

INK = "182B44"
ACCENT = "14616A"
SUBTLE = "536579"
GRID = "D8E3EB"
PALE = "F0F5F8"
NUMBER = "0.00"
PDF_BODY = "TechScopeSans"
PDF_BOLD = "TechScopeSans-Bold"
PDF_FONT_DIR = Path(reportlab.__file__).resolve().parent / "fonts"
pdfmetrics.registerFont(TTFont(PDF_BODY, str(PDF_FONT_DIR / "Vera.ttf")))
pdfmetrics.registerFont(TTFont(PDF_BOLD, str(PDF_FONT_DIR / "VeraBd.ttf")))
pdfmetrics.registerFontFamily(PDF_BODY, normal=PDF_BODY, bold=PDF_BOLD)


def citation(numbers):
    return " ".join(f"[{number}]" for number in numbers)


def pages_for(report):
    snapshot = report["snapshot"]
    sources = snapshot["sources"]
    if any(not ref.get("url", "").startswith("https://") for ref in sources):
        raise ValueError("A required official source URL is missing or invalid.")
    for original in snapshot["pages"]:
        for block in [*original["entries"], original["table"], original["chart"]]:
            if block and any(not isinstance(index, int) or not 1 <= index <= len(sources) for index in block["refs"]):
                raise ValueError("A report citation is missing from the source snapshot.")
        page = {**original, "entries": list(original["entries"])}
        if report["status"] != "Confirmed":
            page["entries"] = [item for item in page["entries"] if item["kind"] != "AI inference"]
        yield page
    for start in range(0, len(sources), 6):
        links = [{"kind": f"[{index}]", "text": f"{row['title']} | {row['locator']}"
                  + (f" | Published {row['published']}" if row.get("published") else ""), "url": row["url"], "refs": []}
                 for index, row in enumerate(sources[start:start + 6], start + 1)]
        yield {"section": "Sources & Methodology", "title": "Official filing links", "entries": links,
               "table": None, "chart": None}


def metadata(report):
    inputs = report["inputs"]
    return f"TechScope AI  /  FY{inputs['fy']}  /  {report['status'].upper()}  /  {report['id'][:10]}"


def text_line(item):
    return f"{item['kind']} | {item['text']} {citation(item['refs'])}".strip()


def pdf_chart(canvas, chart, y):
    x, width, height = 75, 690, 142
    top = y - 24
    bottom = top - height
    values = chart["values"]
    lo, hi = min(0, min(values)), max(0, max(values))
    padding = (hi - lo or 1) * .18
    lo, hi = lo - padding, hi + padding
    def point_y(value):
        return bottom + (value - lo) / (hi - lo) * height
    zero = point_y(0)
    canvas.setFont(PDF_BOLD, 11)
    canvas.setFillColor(colors.HexColor("#" + INK))
    canvas.drawString(x, y, f"{chart['label']} ({chart['unit']})  {citation(chart['refs'])}")
    canvas.setStrokeColor(colors.HexColor("#" + GRID))
    canvas.line(x, zero, x + width, zero)
    for index, (label, value) in enumerate(zip(chart["categories"], values, strict=True)):
        center = x + (index + .5) * width / len(values)
        endpoint = point_y(value)
        canvas.setFillColor(colors.HexColor("#" + ACCENT))
        canvas.rect(center - 36, min(zero, endpoint), 72, abs(endpoint - zero), stroke=0, fill=1)
        canvas.setFillColor(colors.HexColor("#" + INK))
        canvas.setFont(PDF_BODY, 10)
        canvas.drawCentredString(center, endpoint + 6 if value >= 0 else endpoint - 12, f"{value:,.2f}")
        canvas.drawCentredString(center, bottom - 18, label)
    return bottom - 36


def pdf_bytes(report):
    stream = BytesIO()
    width, height = 842, 595
    canvas = Canvas(stream, pagesize=(width, height), pageCompression=1)
    canvas.setTitle(f"TechScope AI | {report['inputs']['focus']} FY{report['inputs']['fy']}")
    heading = ParagraphStyle("heading", fontName=PDF_BOLD, fontSize=27, leading=32, textColor=colors.HexColor("#" + INK))
    copy = ParagraphStyle("copy", fontName=PDF_BODY, fontSize=12, leading=16, textColor=colors.HexColor("#" + INK))
    subtitle = ParagraphStyle("subtitle", fontName=PDF_BOLD, fontSize=12, leading=15, textColor=colors.HexColor("#" + ACCENT))
    cell = ParagraphStyle("cell", fontName=PDF_BODY, fontSize=9, leading=11, textColor=colors.HexColor("#" + INK))
    for index, page in enumerate(pages_for(report), 1):
        def draw(value, style, y):
            para = Paragraph(value, style)
            _, size = para.wrap(738, height)
            if y - size < 42:
                raise ValueError(f"PDF content overflow on page {index}.")
            para.drawOn(canvas, 52, y - size)
            return y - size
        y = draw(escape(page["section"].upper()), subtitle, 544)
        y = draw(escape(page["title"]), heading, y - 8) - 24
        if page["chart"]:
            y = pdf_chart(canvas, page["chart"], y)
        if page["table"]:
            spec = page["table"]
            headers = [Paragraph(f"<b>{escape(value)}</b>", cell) for value in spec["headers"]]
            rows = [[Paragraph(escape(value), cell) for value in row] for row in spec["rows"]]
            widths = [218, 130, 130, 130, 130]
            grid = Table([headers, *rows], colWidths=widths)
            grid.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + PALE)),
                ("LINEBELOW", (0, 0), (-1, -1), .4, colors.HexColor("#" + GRID)),
                ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            _, table_height = grid.wrap(738, height)
            if y - table_height < 42:
                raise ValueError(f"PDF table overflow on page {index}.")
            grid.drawOn(canvas, 52, y - table_height)
            y = draw("Table sources " + citation(spec["refs"]), subtitle, y - table_height - 5) - 13
        for item in page["entries"]:
            content = f"<b>{escape(item['kind'])}</b> &nbsp; {escape(item['text'])} {citation(item['refs'])}"
            if item.get("url"):
                content = f'<link href={quoteattr(item["url"])} color="#14616A">{content}</link>'
            y = draw(content, copy, y) - 10
        canvas.setStrokeColor(colors.HexColor("#" + GRID))
        canvas.line(52, 39, 790, 39)
        canvas.setFillColor(colors.HexColor("#" + SUBTLE))
        canvas.setFont(PDF_BODY, 9)
        canvas.drawString(52, 23, metadata(report))
        canvas.drawRightString(790, 23, f"{index:02}")
        canvas.showPage()
    canvas.save()
    return stream.getvalue()


def pptx_bytes(report):
    presentation = Presentation()
    presentation.slide_width, presentation.slide_height = Inches(13.333), Inches(7.5)
    presentation.core_properties.title = f"TechScope AI | {report['inputs']['focus']}"
    presentation.core_properties.author = "TechScope AI"

    def color(value):
        return RGBColor.from_string(value)

    def box(slide, x, y, w, h, value, size, fill=INK, bold=False, url=None):
        frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        frame.word_wrap = True
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        run = frame.paragraphs[0].add_run()
        run.text = value
        run.font.name, run.font.size, run.font.bold, run.font.color.rgb = "Aptos", Pt(size), bold, color(fill)
        if url:
            run.hyperlink.address = url
        return frame

    for index, page in enumerate(pages_for(report), 1):
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])
        box(slide, .64, .38, 12, .26, page["section"].upper(), 12, ACCENT, True)
        box(slide, .64, .78, 12, 1.05, page["title"], 31, INK, True)
        y = 2.04
        if page["chart"]:
            spec = page["chart"]
            compact = page["table"] is not None
            ch = 1.81 if compact else 3.08
            box(slide, .75, y, 12, .26, f"{spec['label']} ({spec['unit']})  {citation(spec['refs'])}", 13, ACCENT, True)
            data = CategoryChartData()
            data.categories = spec["categories"]
            data.add_series(spec["label"], spec["values"], number_format=NUMBER)
            chart = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.7), Inches(y + .23),
                                           Inches(11.9), Inches(ch), data).chart
            chart.has_legend = False
            chart.has_title = False
            plot = chart.plots[0]
            plot.gap_width = 85
            plot.has_data_labels = True
            plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
            plot.data_labels.number_format = NUMBER
            plot.data_labels.number_format_is_linked = False
            plot.data_labels.font.size = Pt(11)
            chart.value_axis.tick_labels.number_format = NUMBER
            chart.value_axis.tick_labels.number_format_is_linked = False
            span = max(0, max(spec["values"])) - min(0, min(spec["values"])) or 1
            chart.value_axis.minimum_scale = min(0, min(spec["values"])) - (.15 * span if min(spec["values"]) < 0 else 0)
            chart.value_axis.maximum_scale = max(0, max(spec["values"])) + .15 * span
            chart.value_axis.tick_labels.font.size = Pt(10)
            chart.category_axis.tick_labels.font.size = Pt(11)
            chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
            chart.category_axis.major_tick_mark = XL_TICK_MARK.NONE
            chart.series[0].format.fill.solid()
            chart.series[0].format.fill.fore_color.rgb = color(ACCENT)
            # LibreOffice treats an omitted flag as true for this native series.
            # Keep the signed numeric caches and explicitly opt out of inversion.
            invert = OxmlElement("c:invertIfNegative")
            invert.set("val", "0")
            chart.series[0]._element.insert_element_before(invert, "c:cat")
            y += ch + .34
        if page["table"]:
            spec = page["table"]
            dimensions = [3.35, 2.1, 2.1, 2.1, 2.15]
            matrix = [spec["headers"], *spec["rows"]]
            row_height = .35 if page["chart"] else .54
            table = slide.shapes.add_table(len(matrix), len(dimensions), Inches(.65), Inches(y),
                                           Inches(sum(dimensions)), Inches(row_height * len(matrix))).table
            for column, value in zip(table.columns, dimensions, strict=True):
                column.width = Inches(value)
            for i, row in enumerate(matrix):
                for j, value in enumerate(row):
                    cell = table.cell(i, j)
                    cell.margin_top = Inches(.045)
                    cell.margin_bottom = Inches(.035)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = color(PALE if i == 0 or i % 2 == 0 else "FFFFFF")
                    p = cell.text_frame.paragraphs[0]
                    run = p.add_run()
                    run.text = value
                    run.font.name, run.font.size, run.font.bold = "Aptos", Pt(11 if page["chart"] else 14), i == 0
                    run.font.color.rgb = color(INK)
            y += row_height * len(matrix) + .07
            box(slide, .68, y, 12, .22, "Table sources " + citation(spec["refs"]), 10, SUBTLE)
            y += .3
        for item in page["entries"]:
            value = text_line(item)
            size = 13 if page["table"] or page["chart"] else 17
            row_h = max(.32, ceil(len(value) / (135 if size == 13 else 103)) * (.25 if size == 13 else .31))
            if y + row_h > 7.00:
                raise ValueError(f"PowerPoint content overflow on slide {index}.")
            box(slide, .7, y, 11.9, row_h, value, size, url=item.get("url"))
            y += row_h + .13
        box(slide, .68, 7.16, 11.5, .22, metadata(report), 9, SUBTLE)
        box(slide, 12.36, 7.16, .54, .22, f"{index:02}", 9, SUBTLE)
        notes = slide.notes_slide.notes_text_frame
        ids = sorted({n for item in page["entries"] for n in item["refs"]} |
                     {n for block in (page["table"], page["chart"]) if block for n in block["refs"]})
        if ids:
            notes.text = "\n".join(f"[{n}] {report['snapshot']['sources'][n-1]['url']}" for n in ids)
    out = BytesIO()
    presentation.save(out)
    return out.getvalue()
