# Methodology

The design goal is auditability: every number in a report can be traced to a
formula an operator can check by hand. No black-box model, no hidden state.

## Ratios from sums, never averaged ratios

Channel ROI is `sum(ad_revenue) / sum(ad_spend)`. Averaging daily ROIs would
give a quiet Tuesday the same weight as a campaign day and quietly distort
budget decisions. The same rule applies to CTR, CPC, CVR, margin and AOV.

## Two-method month forecast

* **Rhythm method** divides month-to-date revenue by the share of the month
  that had elapsed by the same date last year. It captures seasonality and
  campaign placement, but assumes this year rhymes with last year.
* **Trend method** adds the remaining days at a trimmed recent daily average
  (last 7 days, highest day dropped) scaled by a late-month decay factor. It
  reacts to current momentum, but one spike must not inflate the whole tail,
  hence the trim.

The report shows both, their 50/50 blend, and their relative spread. A wide
spread is information: it tells the operator the month is behaving unlike
last year, or that recent days are unrepresentative. `forecast_error` exists
so each month-end the blend can be scored and the weight re-tuned from
evidence instead of opinion.

## Pace to target

`required_daily = (target - achieved) / remaining_days`, compared against
the recent daily average for an on-track / behind-pace call. This is the
number an operator actually manages day to day.

## Anomaly detection (median / MAD)

Daily revenue is spiky by design (promotions, weekends). Mean/stddev
z-scores are dragged by the very spike they should flag; the modified
z-score based on median absolute deviation is not. `clean_series` replaces
flagged days with the median so campaign spikes do not leak into a forecast
base while keeping the calendar length intact.

## Inventory cover

Cover days = latest stock / average daily units. Below 15 days is a
stockout risk (replenishment lead time usually exceeds that), above 60 days
is slow-moving capital. Alerts include the reorder quantity needed to reach
30 days of cover.

## ABC segmentation

SKUs are classed by cumulative revenue share (A: first 80%, B: to 95%,
C: rest). The SKU that crosses a boundary belongs to the higher class.
