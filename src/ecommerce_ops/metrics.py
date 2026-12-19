"""Aggregation and headline metrics.

Ratios are always computed from summed numerators and denominators, never by
averaging per-row ratios (which would weight a tiny SKU the same as the
largest one).
"""
from __future__ import annotations

from collections import defaultdict
from typing import Callable, Iterable

from .models import DailyRecord


def _ratio(num: float, den: float) -> float | None:
    return num / den if den else None


def aggregate(records: Iterable[DailyRecord]) -> dict:
    """Roll records up into one KPI dict. Empty input yields zeros/Nones."""
    rows = list(records)
    revenue = sum(r.revenue for r in rows)
    cost = sum(r.cost for r in rows)
    spend = sum(r.ad_spend for r in rows)
    ad_rev = sum(r.ad_revenue for r in rows)
    orders = sum(r.orders for r in rows)
    clicks = sum(r.clicks for r in rows)
    impressions = sum(r.impressions for r in rows)
    return {
        "rows": len(rows),
        "revenue": revenue,
        "cost": cost,
        "gross_profit": revenue - cost,
        "gross_margin": _ratio(revenue - cost, revenue),
        "orders": orders,
        "units": sum(r.units for r in rows),
        "aov": _ratio(revenue, orders),
        "ad_spend": spend,
        "ad_revenue": ad_rev,
        "ad_roi": _ratio(ad_rev, spend),
        "fee_ratio": _ratio(spend, revenue),
        "impressions": impressions,
        "clicks": clicks,
        "ctr": _ratio(clicks, impressions),
        "cpc": _ratio(spend, clicks),
        "click_cvr": _ratio(orders, clicks),
        "contribution_after_ads": revenue - cost - spend,
    }


def group_by(records: Iterable[DailyRecord],
             key: Callable[[DailyRecord], str]) -> dict[str, dict]:
    """Aggregate per group, ordered by revenue descending."""
    buckets: dict[str, list[DailyRecord]] = defaultdict(list)
    for r in records:
        buckets[key(r)].append(r)
    out = {name: aggregate(rows) for name, rows in buckets.items()}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["revenue"]))


def by_channel(records: Iterable[DailyRecord]) -> dict[str, dict]:
    return group_by(records, lambda r: r.channel)


def by_category(records: Iterable[DailyRecord]) -> dict[str, dict]:
    return group_by(records, lambda r: r.category)


def by_sku(records: Iterable[DailyRecord]) -> dict[str, dict]:
    return group_by(records, lambda r: r.sku)


def growth(current: float, prior: float) -> float | None:
    """Relative change; None when the prior base is zero (never fake it)."""
    if prior == 0:
        return None
    return (current - prior) / abs(prior)


def share(part: float, total: float) -> float | None:
    return _ratio(part, total)


def daily_revenue(records: Iterable[DailyRecord]) -> list[tuple[str, float]]:
    """Revenue per calendar day, ascending."""
    per_day: dict[str, float] = defaultdict(float)
    for r in records:
        per_day[r.day.isoformat()] += r.revenue
    return sorted(per_day.items())
