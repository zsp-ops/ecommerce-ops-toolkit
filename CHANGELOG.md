# Changelog

## 1.0.0

- Typed daily records with validation; CSV loader with row-level error
  reporting (bad rows reported, good rows still load, no zero-filling).
- KPI aggregation with ratios computed from sums; channel / category / SKU
  rollups ordered by revenue.
- Two-method month forecast (rhythm + trimmed trend, 50/50 blend, spread
  reported) and pace-to-target with on-track call.
- Median/MAD anomaly detection and series cleaning for forecast bases.
- Inventory cover alerts (stockout < 15d, slow-moving > 60d) with reorder
  quantities; ABC SKU segmentation; conversion funnel with biggest-leak.
- Markdown report and zero-dependency HTML dashboard (inline CSS/SVG).
- Deterministic synthetic data generator (seeded) for demos and tests.
- CLI: `demo`, `validate`, `report`, `forecast`. Full unittest suite + CI.
