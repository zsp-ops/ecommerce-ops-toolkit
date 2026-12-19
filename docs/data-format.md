# Data format

One CSV row per day x channel x SKU:

| Column | Type | Notes |
|---|---|---|
| `day` | ISO date | `2026-01-31` |
| `channel` | text | any storefront / channel name |
| `sku` | text | product identifier |
| `category` | text | category label |
| `orders` | int | paid orders |
| `units` | int | units sold |
| `revenue` | float | gross merchandise value |
| `cost` | float | product cost of units sold |
| `ad_spend` | float | advertising spend |
| `ad_revenue` | float | revenue attributed to ads |
| `impressions` | int | ad impressions |
| `clicks` | int | ad clicks |
| `inventory` | int | stock on hand at end of day |

Validation is row-level: bad rows are reported with line numbers, good rows
still load. Missing values are errors, never silently treated as zero —
a zero-filled gap would corrupt every ratio downstream. Thousands separators
in numeric fields are accepted. Unknown extra columns are reported and
ignored; missing required columns are reported up front.

Generate a sample file with:

```bash
ecommerce-ops demo --csv sample.csv
ecommerce-ops validate sample.csv
ecommerce-ops report sample.csv --target 10000000 --format html -o report.html
```
