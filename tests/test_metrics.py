import unittest
from datetime import date

from ecommerce_ops.metrics import aggregate, by_channel, daily_revenue, growth
from ecommerce_ops.models import DailyRecord


def rec(day=1, channel="a", revenue=1000.0, spend=200.0, ad_rev=800.0,
        orders=10, clicks=100, impressions=5000, cost=500.0, units=12):
    return DailyRecord(day=date(2026, 1, day), channel=channel, sku="S1",
                       category="c", orders=orders, units=units,
                       revenue=revenue, cost=cost, ad_spend=spend,
                       ad_revenue=ad_rev, impressions=impressions,
                       clicks=clicks, inventory=100)


class AggregateTest(unittest.TestCase):
    def test_headline_ratios(self):
        k = aggregate([rec(), rec(day=2)])
        self.assertEqual(k["revenue"], 2000)
        self.assertAlmostEqual(k["ad_roi"], 4.0)
        self.assertAlmostEqual(k["fee_ratio"], 0.2)
        self.assertAlmostEqual(k["gross_margin"], 0.5)
        self.assertAlmostEqual(k["aov"], 100)
        self.assertAlmostEqual(k["ctr"], 0.02)
        self.assertAlmostEqual(k["cpc"], 2.0)
        self.assertAlmostEqual(k["click_cvr"], 0.1)
        self.assertEqual(k["contribution_after_ads"], 600)

    def test_ratio_from_sums_not_average_of_ratios(self):
        # A tiny high-ROI row must not outweigh the large low-ROI row.
        k = aggregate([rec(revenue=100, spend=10, ad_rev=100),
                       rec(day=2, revenue=10000, spend=5000, ad_rev=5000)])
        self.assertAlmostEqual(k["ad_roi"], 5100 / 5010)

    def test_empty_and_zero_denominators(self):
        k = aggregate([])
        self.assertEqual(k["revenue"], 0)
        self.assertIsNone(k["ad_roi"])
        self.assertIsNone(aggregate([rec(spend=0, ad_rev=0)])["ad_roi"])

    def test_group_order_and_daily(self):
        rows = [rec(channel="small", revenue=100),
                rec(channel="big", revenue=900), rec(day=2, revenue=50)]
        self.assertEqual(list(by_channel(rows)), ["big", "small", "a"])
        self.assertEqual(daily_revenue(rows),
                         [("2026-01-01", 1000), ("2026-01-02", 50)])

    def test_growth_zero_base_is_none(self):
        self.assertIsNone(growth(100, 0))
        self.assertAlmostEqual(growth(110, 100), 0.1)
        self.assertAlmostEqual(growth(90, 100), -0.1)

    def test_record_validation(self):
        with self.assertRaises(ValueError):
            rec(revenue=-1)
        with self.assertRaises(ValueError):
            rec(clicks=99999)


if __name__ == "__main__":
    unittest.main()
