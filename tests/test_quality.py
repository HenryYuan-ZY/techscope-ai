from io import BytesIO
from pathlib import Path
from shutil import which
from subprocess import run
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pypdf import PdfReader
from pptx import Presentation

from analysis import calculate, load_data, ratio_quality, segment_changes
from report_export import pdf_bytes, pptx_bytes
from reporting import ReportStore, build_report
from research import create_run, load_disclosures, question_evidence
from strategy import growth_bridge, margin_bridge


class QualityTests(TestCase):
    @classmethod
    def setUpClass(cls):
        financials, cls.segments, cls.sources = load_data()
        cls.data = calculate(financials)
        cls.current = cls.data.query("fy == 2026")
        cls.disclosures = load_disclosures()

    def report(self):
        return {**build_report(self.data, self.current, self.segments, self.sources,
                               self.disclosures, "Lenovo", "revenue_growth", "growth"), "status": "Draft"}

    def test_negative_ooxml_and_workbook(self):
        data = pptx_bytes(self.report())
        with ZipFile(BytesIO(data)) as archive:
            chart = ET.fromstring(archive.read("ppt/charts/chart1.xml"))
            self.assertEqual(chart.find(".//{*}invertIfNegative").attrib["val"], "0")
            value = float(chart.find(".//{*}numCache/{*}pt/{*}v").text)
            self.assertAlmostEqual(value, -8.20553, places=4)
            self.assertLess(float(chart.find(".//{*}valAx/{*}scaling/{*}min").attrib["val"]), value)
            self.assertEqual(chart.find(".//{*}dLbls/{*}numFmt").attrib["formatCode"], "0.00")
            name = next(p for p in archive.namelist() if p.startswith("ppt/embeddings/") and p.endswith(".xlsx"))
            with ZipFile(BytesIO(archive.read(name))) as workbook:
                sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
                self.assertAlmostEqual(float(sheet.find(".//{*}c[@r='B2']/{*}v").text), value)

    @skipUnless(which("soffice") and which("pdftotext"), "LibreOffice and Poppler are needed for rendered chart verification")
    def test_libreoffice_renders_signed_native_label(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            pptx = work / "sign.pptx"
            pptx.write_bytes(pptx_bytes(self.report()))
            run(["soffice", f"-env:UserInstallation={(work/'profile').as_uri()}",
                 "--headless", "--convert-to", "pdf", "--outdir", str(work), str(pptx)],
                check=True, capture_output=True, timeout=50)
            text = run(["pdftotext", "-f", "2", "-l", "2", str(work / "sign.pdf"), "-"],
                       check=True, capture_output=True, text=True, timeout=15).stdout
            self.assertIn("-8.21", text)

    def test_nm_keeps_raw_margin_and_classifies_missing_and_zero(self):
        view = segment_changes(self.segments, self.current)
        hp = view.query("segment == 'Corporate Investments'").iloc[0]
        self.assertEqual(hp.margin_status, "NM")
        self.assertEqual(hp.margin, -10600.0)
        self.assertEqual(hp.growth_status, "N/A")
        self.assertEqual(ratio_quality(float("nan"), 0)[0], "N/A")
        self.assertEqual(ratio_quality(1700., 40)[0], "NM")
        self.assertEqual(ratio_quality(8., 100)[0], "OK")
        report = self.report()
        self.assertTrue(any(row["value_pct"] == -10600 for row in report["snapshot"]["segment_ratio_quality"]))
        text = " ".join(page.extract_text() for page in PdfReader(BytesIO(pdf_bytes(report))).pages)
        self.assertIn("NM", text)
        self.assertNotIn("-10600", text)

    def test_bridges_reconcile_and_trend_scopes(self):
        rows = dict(tuple(self.current.groupby("company")))
        lenovo, dell = rows["Lenovo"].iloc[0], rows["Dell"].iloc[0]
        bridge = growth_bridge(self.data, self.current, self.segments, "Lenovo")
        self.assertAlmostEqual(sum(v for _, v in bridge), lenovo.revenue - lenovo.prior_revenue, places=3)
        gross, costs, delta = margin_bridge(lenovo, dell)
        self.assertAlmostEqual(delta, lenovo.operating_margin - dell.operating_margin)
        self.assertAlmostEqual(delta, gross - costs)
        result, _ = question_evidence("Compare Lenovo and Dell revenue growth from FY2024 to FY2026.",
                                      self.current, self.sources, self.disclosures, self.data)
        self.assertEqual(len(result), 2)
        self.assertTrue(all("FY2024" in card["text"] and "FY2026" in card["text"] for card in result))
        result, _ = question_evidence("Explain Lenovo revenue growth and operating margin compared to Dell and HP.",
                                      self.current, self.sources, self.disclosures, self.data)
        self.assertIn("less net operating expense burden", str(result))
        self.assertTrue(any(card["id"] == "L26-MIX" for card in result))

    def test_offline_model_missing_source_and_rejected_status(self):
        r = self.report()
        evidence = r["snapshot"]["evidence"]
        with patch("research.local_answer", side_effect=OSError("Model offline")):
            offline = create_run("Explain.", ["Lenovo"], 2026, "local", evidence)
        self.assertTrue(offline["issues"])
        with TemporaryDirectory() as directory:
            store = ReportStore(Path(directory) / "cases.sqlite3")
            key = store.save_report(r)
            store.review_report(key, "Rejected", "Example rejected review")
            rejected = store.get_report(key)
            self.assertEqual(rejected["status"], "Rejected")
            self.assertIn("REJECTED", PdfReader(BytesIO(pdf_bytes(rejected))).pages[0].extract_text())
            deck = Presentation(BytesIO(pptx_bytes(rejected)))
            self.assertTrue(any(shape.has_text_frame and "REJECTED" in shape.text for shape in deck.slides[0].shapes))
        r["snapshot"]["sources"][0]["url"] = ""
        for render in (pdf_bytes, pptx_bytes):
            with self.assertRaisesRegex(ValueError, "source URL"):
                render(r)
