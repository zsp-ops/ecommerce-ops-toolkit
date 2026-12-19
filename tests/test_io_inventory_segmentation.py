import math
import tempfile
import unittest
from datetime import date
from pathlib import Path

from ecommerce_ops.inventory import classify_cover, days_of_cover, stock_alerts
from ecommerce_ops.io_csv import load_csv, parse_rows, write_csv
from ecommerce_ops.models import DailyRecord
from ecommerce_ops.segmentation import abc_classification, biggest_leak, funnel
from ecommerce_ops.synthetic import generate


def row(**over):
    base = {"day": "2026-01-01", "channel": "a", "sku": "S1", "category": "c",
            "orders": "10", "units": "12", "revenue": "1,000", "cost": "500",
            "ad_spend": "200", "ad_revenue": "800", "impressions": "5000",
            "clicks": "100", "inventory": "100"}
    base.update(over)
    return base


class IoTest(unittest.TestCase):
    def test_parse_good_and_bad_rows(self):
        result = parse_rows([row(), row(revenue="oops"), row(sku="")])
        self.assertEqual(len(result.records), 1)
        self.assertEqual(len(result.errors), 2)
        self.assertIn("line 3", result.errors[0])

    def test_csv_roundtrip(self):
        records = generate(days=3)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            write_csv(records, path)
            loaded = load_csv(path)
        self.assertTrue(loaded.ok, loaded.errors)
        self.assertEqual(len(loaded.records), len(records))
        self.assertAlmostEqual(sum(r.revenue for r in loaded.records),
                               sum(r.revenue for r in records))


class InventoryTest(unittest.TestCase):
    def test_cover_and_classification(self):
        self.assertEqual(days_of_cover(100, 10), 10)
        self.assertTrue(math.isinf(days_of_cover(100, 0)))
        self.assertEqual(classify_cover(10), "stockout_risk")
        self.assertEqual(classify_cover(30), "healthy")
        self.assertEqual(classify_cover(90), "slow_moving")

    def test_alerts_use_latest_stock(self):
        def rec(day, units, inventory):
            return DailyRecord(date(2026, 1, day), "a", "S1", "c", 1, units,
                               100, 50, 10, 30, 1000, 10, inventory)
        alerts = stock_alerts([rec(1, 10, 500), rec(2, 10, 50)])
        self.assertEqual(alerts[0].stock, 50)
        self.assertEqual(alerts[0].status, "stockout_risk")
        self.assertEqual(alerts[0].reorder_units, 250)  # 30d x 10 - 50


class SegmentationTest(unittest.TestCase):
    def test_abc(self):
        classes = abc_classification(
            {"big": 800, "mid": 150, "small": 40, "tiny": 10})
        self.assertEqual(classes["big"], "A")
        self.assertEqual(classes["mid"], "B")
        self.assertEqual(classes["tiny"], "C")

    def test_funnel(self):
        steps = funnel([("view", 1000), ("click", 200), ("order", 20)])
        self.assertIsNone(steps[0]["step_cvr"])
        self.assertAlmostEqual(steps[1]["step_cvr"], 0.2)
        self.assertAlmostEqual(steps[2]["overall_cvr"], 0.02)
        self.assertEqual(biggest_leak(
            [("view", 1000), ("click", 200), ("order", 20)])["stage"], "order")


class SyntheticTest(unittest.TestCase):
    def test_deterministic_and_complete(self):
        a, b = generate(days=31), generate(days=31)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 31 * 6 * 2)
        self.assertNotEqual(generate(seed=1), generate(seed=2))


if __name__ == "__main__":
    unittest.main()
