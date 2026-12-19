"""End-to-end demo on synthetic data: python examples/demo.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecommerce_ops import generate, markdown_report  # noqa: E402

if __name__ == "__main__":
    records = generate(days=18, seed=42)
    total = sum(r.revenue for r in records)
    print(markdown_report(records, target=round(total * 1.75)))
