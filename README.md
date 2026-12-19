# ecommerce-ops-toolkit

Dependency-free Python analytics for ecommerce operations: KPI aggregation,
two-method month forecasting, pace-to-target, anomaly detection, inventory
alerts, ABC segmentation, and self-contained reports. Built from real
operating practice, **fully desensitized** — every number in the examples,
tests and sample data is synthetic; there is no business data, no account
information and no credential anywhere in this repository.

## Why

Marketplace backends export rows; operators need answers: *Where will the
month land? What must each remaining day deliver to hit target? Which SKUs
run out first? Was that spike a campaign or a data error?* This toolkit
answers those with auditable formulas instead of a black-box model — every
figure in a report can be checked by hand. See
[docs/methodology.md](docs/methodology.md).

## Quick start

```bash
git clone https://github.com/zsp-ops/ecommerce-ops-toolkit
cd ecommerce-ops-toolkit
pip install -e .            # or just use PYTHONPATH=src, zero dependencies

ecommerce-ops demo --days 18 --target 10000000
ecommerce-ops demo --format html -o report.html     # self-contained dashboard
ecommerce-ops validate your-export.csv              # row-level error report
ecommerce-ops report your-export.csv --target 5000000 --format html -o r.html
ecommerce-ops forecast --mtd 5622987 \
  --daily 276128,290000,265000,281000,274000,288000,270000 \
  --remaining 13 --prior-share 0.55 --target 9840228
```

Demo output (synthetic data, seed 42):

```text
Revenue 5,622,987 · orders 38,435 · AOV 146 · gross margin 47.5% ·
ad ROI 3.30 · fee ratio 12.4%

Month forecast (two-method blend)
- Rhythm method: 10,223,613
- Trend method: 9,033,171 (recent daily used: 276,128)
- Blended: 9,628,392 (method spread 12.4%)

Pace to target
- Completion 57.1%; remaining 4,217,241 over 13 days = 324,403/day

Anomalous days (median/MAD): 2026-01-11 spike, 2026-01-12 spike
Inventory alerts: SKU-B01 stockout_risk, cover 9d
```

A rendered sample dashboard is in
[examples/sample-report.html](examples/sample-report.html) and the sample
dataset in [examples/data/synthetic-31d.csv](examples/data/synthetic-31d.csv).

## Features

| Area | What it does |
|---|---|
| Metrics | Revenue, AOV, gross margin, ad ROI, fee ratio, CTR/CPC/CVR, contribution after ads — ratios always from summed numerators/denominators, never averaged ratios |
| Rollups | By channel / category / SKU, ordered by revenue; daily series; growth with honest `None` on a zero base |
| Forecast | Rhythm method (MTD ÷ last year's elapsed share) blended 50/50 with a trimmed trend method (recent 7 days, highest day dropped, late-month decay); both components and their spread reported |
| Pace | Required daily sales to hit target, completion %, on-track call vs recent daily average |
| Anomalies | Median/MAD modified z-scores (campaign spikes don't drag the baseline); series cleaning so spikes don't leak into forecast bases |
| Inventory | Cover days per SKU, stockout risk < 15d, slow-moving > 60d, reorder quantity to 30d cover |
| Segmentation | ABC classes by cumulative revenue share; conversion funnel with step/overall CVR and biggest leak |
| Reports | Markdown for chat/docs; HTML dashboard with inline CSS/SVG and **zero external requests** — emailable and archivable |
| Data IO | CSV loader with row-level validation: bad rows reported with line numbers, good rows still load, missing values are errors, never zero-filled |
| Synthetic data | Seeded generator (weekend lift, campaign spike, replenishment) — same seed, same dataset, anywhere |

## Library use

```python
from ecommerce_ops import generate, markdown_report, blended_forecast

records = generate(days=18, seed=42)          # or load_csv("export.csv")
print(markdown_report(records, target=10_000_000))

f = blended_forecast(mtd=5_622_987, daily=[276_128] * 7, remaining_days=13,
                     prior_elapsed_share=0.55, decay=0.95)
print(f.rhythm, f.trend, f.blended, f.spread)
```

Input format is documented in [docs/data-format.md](docs/data-format.md):
one row per day × channel × SKU.

## Tests

26 unit tests plus doctests, hand-checkable numbers, CI on Python
3.10–3.12 (`.github/workflows/tests.yml`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Design rules

- Pure standard library, Python ≥ 3.10. Nothing to install, nothing to break.
- Missing data is reported, never zero-filled or silently dropped.
- A forecast shows its components and disagreement, not false precision.
- Synthetic data only in this repo — bring your own export at runtime.

## 中文说明

电商运营分析工具包：KPI 聚合（渠道/类目/SKU）、月度销售双法预测
（节奏法 + 趋势法平均，含方法分歧度）、目标剩余日均与守线判断、
MAD 异常日检测、库存覆盖预警（<15 天断货风险 / >60 天慢销，含补货量）、
ABC 分级、转化漏斗、Markdown 报告与零依赖 HTML 看板。
全部示例与测试数据为合成数据，不含任何真实业务数据。

## License

MIT
