import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ecommerce_ops.cli import main
from ecommerce_ops.io_csv import write_csv
from ecommerce_ops.report import html_report, markdown_report
from ecommerce_ops.synthetic import generate


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.records = generate(days=18)

    def test_markdown_sections(self):
        text = markdown_report(self.records, target=10_000_000)
        for needle in ("By channel", "By category", "Month forecast",
                       "Pace to target", "Inventory alerts", "ABC"):
            self.assertIn(needle, text)

    def test_html_is_self_contained(self):
        text = html_report(self.records, target=10_000_000)
        self.assertIn("<svg", text)
        self.assertNotIn("http://", text)
        self.assertNotIn("https://", text)
        self.assertNotIn("<script", text)

    def test_empty_records_do_not_crash(self):
        self.assertIn("Revenue", markdown_report([]))
        self.assertIn("<html", html_report([]))


class CliTest(unittest.TestCase):
    def run_cli(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(argv)
        return code, buf.getvalue()

    def test_demo_and_forecast(self):
        code, out = self.run_cli(["demo", "--days", "18",
                                  "--target", "10000000"])
        self.assertEqual(code, 0)
        self.assertIn("Month forecast", out)
        code, out = self.run_cli(
            ["forecast", "--mtd", "5500", "--daily", "300,300,300",
             "--remaining", "10", "--prior-share", "0.55",
             "--target", "10000"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertIn("blended", payload["forecast"])
        self.assertIn("required_daily", payload["pace"])

    def test_validate_and_report_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "data.csv"
            write_csv(generate(days=5), csv_path)
            code, out = self.run_cli(["validate", str(csv_path)])
            self.assertEqual(code, 0)
            self.assertIn("valid rows", out)
            html_path = Path(tmp) / "r.html"
            code, _ = self.run_cli(["report", str(csv_path),
                                    "--format", "html", "-o", str(html_path)])
            self.assertEqual(code, 0)
            self.assertIn("<svg", html_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
