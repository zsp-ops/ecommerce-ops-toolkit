"""Ecommerce operations analytics: metrics, forecasting, inventory alerts.

Dependency-free, fully desensitized. Demo data is synthetic.
"""
from .anomaly import clean_series, detect_anomalies
from .forecast import blended_forecast, pace_to_target
from .inventory import days_of_cover, stock_alerts
from .io_csv import load_csv, write_csv
from .metrics import aggregate, by_category, by_channel, by_sku, growth
from .models import DailyRecord
from .report import html_report, markdown_report
from .segmentation import abc_classification, funnel
from .synthetic import generate

__version__ = "1.0.0"
__all__ = [
    "DailyRecord", "aggregate", "by_channel", "by_category", "by_sku",
    "growth", "blended_forecast", "pace_to_target", "detect_anomalies",
    "clean_series", "days_of_cover", "stock_alerts", "abc_classification",
    "funnel", "load_csv", "write_csv", "generate", "markdown_report",
    "html_report", "__version__",
]
