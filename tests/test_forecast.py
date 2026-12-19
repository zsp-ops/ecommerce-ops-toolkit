import unittest

from ecommerce_ops.anomaly import clean_series, detect_anomalies
from ecommerce_ops.forecast import (blended_forecast, forecast_error,
                                    pace_to_target, rhythm_forecast,
                                    trimmed_daily_average)


class ForecastTest(unittest.TestCase):
    def test_rhythm(self):
        self.assertAlmostEqual(rhythm_forecast(550, 0.55), 1000)
        with self.assertRaises(ValueError):
            rhythm_forecast(550, 0)
        with self.assertRaises(ValueError):
            rhythm_forecast(550, 1.2)

    def test_trimmed_average_drops_spike(self):
        daily = [100, 100, 100, 100, 100, 100, 1000]
        self.assertAlmostEqual(trimmed_daily_average(daily), 100)

    def test_blend_is_midpoint_by_default(self):
        f = blended_forecast(mtd=5500, daily=[300] * 7, remaining_days=10,
                             prior_elapsed_share=0.55, decay=1.0)
        self.assertAlmostEqual(f.rhythm, 10000)
        self.assertAlmostEqual(f.trend, 8500)
        self.assertAlmostEqual(f.blended, 9250)
        self.assertGreater(f.spread, 0)

    def test_pace(self):
        p = pace_to_target(10000, 6000, 10, recent_daily=450)
        self.assertAlmostEqual(p.required_daily, 400)
        self.assertAlmostEqual(p.completion, 0.6)
        self.assertTrue(p.on_track)
        self.assertFalse(pace_to_target(10000, 6000, 10, 300).on_track)
        self.assertTrue(pace_to_target(10000, 10000, 0).on_track)

    def test_forecast_error(self):
        self.assertAlmostEqual(forecast_error(105, 100), 0.05)
        self.assertIsNone(forecast_error(105, 0))


class AnomalyTest(unittest.TestCase):
    def test_spike_and_dip(self):
        series = [100, 102, 98, 101, 99, 100, 500, 100, 101, 20]
        found = {a.index: a.direction for a in detect_anomalies(series)}
        self.assertEqual(found.get(6), "spike")
        self.assertEqual(found.get(9), "dip")

    def test_flat_series_no_anomalies(self):
        self.assertEqual(detect_anomalies([100] * 10), [])

    def test_clean_series_replaces_spike_with_median(self):
        series = [100, 102, 98, 101, 99, 100, 500]
        cleaned = clean_series(series)
        self.assertEqual(len(cleaned), len(series))
        self.assertLess(cleaned[6], 200)


if __name__ == "__main__":
    unittest.main()
