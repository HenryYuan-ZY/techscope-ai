import asyncio
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
from zipfile import ZipFile

from pptx import Presentation
from pypdf import PdfReader
from starlette.responses import Response
from streamlit.web.server.starlette.starlette_gzip_middleware import SelectiveGZipMiddleware

from analysis import calculate, load_data
import local_services
from reporting import build_report, digest, ReportStore
from report_export import pdf_bytes, pptx_bytes
from research import load_disclosures


class ReportTests(TestCase):
    @classmethod
    def setUpClass(cls):
        financials, cls.segments, cls.sources = load_data()
        cls.financials = calculate(financials)
        cls.disclosures = load_disclosures()

    def make_report(self, year=2026, metric="revenue_growth", focus="Dell", **kwargs):
        current = self.financials.loc[self.financials.fy.eq(year)]
        return build_report(self.financials, current, self.segments, self.sources, self.disclosures,
                            focus, metric, "growth", **kwargs)

    def test_values_traceability_and_caveats(self):
        report = self.make_report()
        snap = report["snapshot"]
        self.assertEqual(digest(snap), report["snapshot_sha256"])
        peer = next(page for page in snap["pages"] if page["section"] == "Competitive Benchmarking")
        dell = peer["chart"]["categories"].index("Dell")
        expected = self.financials.query("company=='Dell' and fy==2026").iloc[0].revenue_growth
        self.assertAlmostEqual(peer["chart"]["values"][dell], expected, places=9)
        self.assertTrue(any(row["document_sha256"] for row in snap["sources"] if "document_sha256" in row))
        for page in snap["pages"]:
            for block in [*page["entries"], page["table"], page["chart"]]:
                if block:
                    self.assertTrue(all(1 <= number <= len(snap["sources"]) for number in block["refs"]))
        self.assertIn("FY2026 only", json.dumps(self.make_report(2024)["snapshot"]))

    def test_pdf_and_native_pptx(self):
        report = {**self.make_report(metric="fcf"), "status": "Draft"}
        pdf = PdfReader(BytesIO(pdf_bytes(report)))
        ppt_data = pptx_bytes(report)
        slides = Presentation(BytesIO(ppt_data)).slides
        self.assertEqual(len(pdf.pages), len(slides))
        self.assertIn("DRAFT", pdf.pages[0].extract_text())
        self.assertTrue(any(page.get("/Annots") for page in pdf.pages))
        charts = [shape.chart for slide in slides for shape in slide.shapes if shape.has_chart]
        tables = [shape.table for slide in slides for shape in slide.shapes if shape.has_table]
        self.assertEqual(len(charts), 3)
        self.assertEqual(len(tables), 4)
        with ZipFile(BytesIO(ppt_data)) as archive:
            self.assertEqual(sum(name.endswith(".xlsx") for name in archive.namelist()), 3)
            self.assertTrue(any(b"https://" in archive.read(name) for name in archive.namelist()
                                if name.startswith("ppt/slides/_rels/")))

    def test_ai_review_gate_and_sqlite_compatibility(self):
        card = next(item for item in self.make_report()["snapshot"]["evidence"] if item["id"] == "D26-ISG")
        saved = {"id": "test-run", "status": "Confirmed", "mode": "local", "takeaway": "Server demand was material.",
                 "evidence": [card], "citations": [card["id"]], "issues": []}
        report = self.make_report(ai_mode="saved", saved_run=saved)
        with TemporaryDirectory() as folder:
            store = ReportStore(Path(folder) / "runs.sqlite3")
            record = store.save_report(report)
            self.assertFalse(store.recent())
            draft = store.get_report(record)
            text = lambda pdf: "".join(page.extract_text() for page in PdfReader(BytesIO(pdf)).pages)
            self.assertNotIn(saved["takeaway"], text(pdf_bytes(draft)))
            store.review_report(record, "Confirmed", "Checked source and inference")
            final = store.get_report(record)
            self.assertIn(saved["takeaway"], text(pdf_bytes(final)))
            self.assertEqual(draft["snapshot_sha256"], final["snapshot_sha256"])
            with self.assertRaises(ValueError):
                store.review_report(record, "Rejected", "No overwrite")
            with self.assertRaises(ValueError):
                self.make_report(2025, ai_mode="saved", saved_run=saved)


class CompatibilityTests(TestCase):
    def test_streamlit_response_order(self):
        async def check(accept_encoding):
            messages = []
            async def receive():
                return {"type": "http.request"}
            async def send(message):
                messages.append(message["type"])
            app = SelectiveGZipMiddleware(Response(b"media payload", headers={"content-encoding": "identity"}))
            await app({"type": "http", "path": "/media/test", "headers": [(b"accept-encoding", accept_encoding)]},
                      receive, send)
            self.assertEqual(messages, ["http.response.start", "http.response.body"])
        for encoding in (b"identity", b"gzip"):
            asyncio.run(check(encoding))

    def test_reuse_healthy_services_and_protect_foreign_port(self):
        with TemporaryDirectory() as folder, mock.patch.object(local_services, "STATE", Path(folder)):
            (Path(folder) / "dashboard-port.txt").write_text("8502", encoding="ascii")
            with mock.patch.object(local_services, "dashboard_ready", return_value=True), \
                    mock.patch.object(local_services, "model_ready", return_value=True), \
                    mock.patch.object(local_services.subprocess, "Popen") as spawn:
                self.assertEqual(local_services.ensure_dashboard(), (8502, None))
                self.assertIsNone(local_services.ensure_model()[1])
                spawn.assert_not_called()
            with mock.patch.object(local_services, "model_ready", return_value=False), \
                    mock.patch.object(local_services, "listening", return_value=True):
                with self.assertRaisesRegex(OSError, "occupied"):
                    local_services.ensure_model()
