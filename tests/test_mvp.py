from decimal import Decimal
from math import isnan
import unittest

from streamlit.testing.v1 import AppTest

from analysis import METRICS, build_brief, calculate, load_data, segment_changes, validate


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.segments, cls.sources = load_data()
        cls.financials = calculate(cls.raw)
        cls.current = cls.financials[cls.financials["fy"].eq(2026)]

    def test_snapshot_reconciles(self):
        self.assertEqual(len(self.raw), 9)
        self.assertEqual(len(self.segments), 24)
        self.assertTrue(all(validate(self.raw, self.segments, self.sources).values()))

    def test_bad_revenue_fails_reporting_check(self):
        broken = self.raw.copy()
        broken.loc[0, "gross_profit"] += 1
        self.assertFalse(validate(broken, self.segments, self.sources)["Revenue less cost ties to gross profit"])

    def test_missing_reference_fails_check(self):
        broken = self.raw.copy()
        broken.loc[0, "segment_source_id"] = "unregistered"
        self.assertFalse(validate(broken, self.segments, self.sources)["Required values and source references are present"])

    def test_incomplete_fiscal_year_fails_check(self):
        filtered_financials = self.raw[self.raw["fy"] != 2025]
        filtered_segments = self.segments[self.segments["fy"] != 2025]
        checks = validate(filtered_financials, filtered_segments, self.sources)
        self.assertFalse(checks["All company-year pairs are present and keys are unique"])

    def test_nonfinite_input_fails_check(self):
        broken = self.raw.copy()
        broken.loc[0, "rd"] = float("inf")
        self.assertFalse(validate(broken, self.segments, self.sources)["Required values and source references are present"])

    def test_all_group_metrics_against_decimal_reference(self):
        for disclosed, calculated in zip(self.raw.itertuples(), self.financials.itertuples()):
            with self.subTest(company=disclosed.company, fy=disclosed.fy):
                def value(key):
                    return Decimal(str(getattr(disclosed, key)))
                sales = value("revenue")
                gross = sales - value("cost_of_revenue")
                expected = {
                    "revenue": sales,
                    "revenue_growth": (sales - value("prior_revenue")) * 100 / value("prior_revenue"),
                    "gross_profit": gross,
                    "gross_margin": gross * 100 / sales,
                    "operating_profit": value("operating_profit"),
                    "operating_margin": value("operating_profit") * 100 / sales,
                    "net_profit": value("net_profit"),
                    "rd": value("rd"),
                    "rd_intensity": value("rd") * 100 / sales,
                    "fcf": value("operating_cash") - value("capital_investment"),
                }
                self.assertEqual(set(expected), set(METRICS))
                for key, expected_value in expected.items():
                    self.assertAlmostEqual(getattr(calculated, key), float(expected_value), places=8, msg=key)

    def test_all_segment_metrics_against_decimal_reference(self):
        lookup = self.segments.set_index(["company", "fy", "segment"])
        view = segment_changes(self.segments, self.financials)
        for result in view.itertuples():
            with self.subTest(company=result.company, fy=result.fy, segment=result.segment):
                disclosed = lookup.loc[(result.company, result.fy, result.segment)]
                prior_year = (result.company, result.fy - 1, result.segment)
                revenue = Decimal(str(disclosed["revenue"]))
                self.assertEqual(result.revenue, disclosed["revenue"])
                self.assertEqual(result.segment_profit, disclosed["segment_profit"])
                if revenue > 0:
                    profit = Decimal(str(disclosed["segment_profit"]))
                    self.assertAlmostEqual(result.margin, float(100 * profit / revenue), places=8)
                else:
                    self.assertTrue(isnan(result.margin))
                prior = Decimal(str(lookup.loc[prior_year, "revenue"])) if prior_year in lookup.index else Decimal(0)
                if prior > 0:
                    growth = (revenue - prior) * 100 / prior
                    self.assertAlmostEqual(result.growth, float(growth), places=8)
                else:
                    self.assertTrue(isnan(result.growth))

    def test_independent_cross_checks(self):
        rows = self.financials.set_index(["company", "fy"])
        self.assertAlmostEqual(rows.loc[("Lenovo", 2026), "revenue_growth"], 20.263752, places=5)
        self.assertAlmostEqual(rows.loc[("Lenovo", 2026), "fcf"], 2164.731, places=3)
        self.assertAlmostEqual(rows.loc[("Dell", 2024), "operating_margin"], 6.11931, places=5)
        self.assertEqual(rows.loc[("HP Inc.", 2026), "fcf"], 3185)

    def test_segment_recast_and_zero_prior_denominator(self):
        rows = self.segments.set_index(["company", "fy", "segment"])
        self.assertEqual(rows.loc[("HP Inc.", 2025, "Printing"), "revenue"], 16764)
        changes = segment_changes(self.segments, self.current)
        zero_prior = changes["company"].eq("HP Inc.") & changes["segment"].eq("Corporate Investments")
        self.assertTrue(changes.loc[zero_prior, "growth"].isna().all())

    def test_brief_references_current_and_prior_disclosures(self):
        text = build_brief(self.current, self.financials, self.segments, self.sources, "fcf", False)
        for expected in ["Draft for analyst review", "L26 · cash", "L25 · segments", "D26 · cash", "H26 · segments", "Implications for Lenovo"]:
            self.assertIn(expected, text)


class AppTests(unittest.TestCase):
    def test_default_dashboard_and_controls(self):
        app = AppTest.from_file("app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.header[0].value, "Revenue growth · FY2026")
        self.assertEqual(app.metric[0].value, "20.26%")
        app.multiselect[0].set_value(["Dell"])
        app.selectbox[0].select(2024)
        app.selectbox[1].select("operating_profit")
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.header[0].value, "Operating profit · FY2024")
        self.assertEqual(app.metric[0].value, "5.41 bn")
        app.checkbox[0].check().run()
        self.assertTrue(any("Checklist confirmed by viewer" in item.value for item in app.markdown))
        app.multiselect[0].set_value([]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.info[0].value, "Choose at least one company to begin.")

    def test_all_metrics_render(self):
        app = AppTest.from_file("app.py").run()
        for metric in METRICS:
            with self.subTest(metric=metric):
                app.selectbox[1].select(metric).run()
                self.assertFalse(app.exception)

    def test_scoreboard_keeps_amounts_and_percentages_numeric(self):
        app = AppTest.from_file("app.py").run()
        scoreboard = app.dataframe[0].value
        self.assertEqual(scoreboard.nsmallest(3, "revenue")["company"].tolist(), ["HP Inc.", "Lenovo", "Dell"])
        self.assertAlmostEqual(scoreboard["revenue"].iloc[0], 83.074555)
        self.assertAlmostEqual(scoreboard["revenue_growth"].iloc[0], 20.263754, places=5)


if __name__ == "__main__":
    unittest.main()
