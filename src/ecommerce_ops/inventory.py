"""Inventory cover and replenishment alerts."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from .models import DailyRecord

STOCKOUT_DAYS = 15
SLOW_DAYS = 60


def days_of_cover(stock: float, avg_daily_units: float) -> float:
    """Days until stock runs out at the current sell-through rate."""
    if stock < 0 or avg_daily_units < 0:
        raise ValueError("stock and avg_daily_units must be >= 0")
    if avg_daily_units == 0:
        return math.inf
    return stock / avg_daily_units


def classify_cover(days: float) -> str:
    if days < STOCKOUT_DAYS:
        return "stockout_risk"
    if days > SLOW_DAYS:
        return "slow_moving"
    return "healthy"


@dataclass(frozen=True)
class StockAlert:
    sku: str
    stock: int
    avg_daily_units: float
    cover_days: float
    status: str
    reorder_units: int  # units needed to reach the healthy floor


def stock_alerts(records: Iterable[DailyRecord],
                 target_cover_days: float = 30) -> list[StockAlert]:
    """Per-SKU alerts from the latest stock snapshot in ``records``.

    Sell-through is total units divided by the number of distinct days the
    SKU appears, so SKUs listed mid-period are not understated.
    """
    rows = list(records)
    skus = sorted({r.sku for r in rows})
    alerts = []
    for sku in skus:
        mine = [r for r in rows if r.sku == sku]
        latest = max(mine, key=lambda r: r.day)
        days_seen = len({r.day for r in mine})
        avg_daily = sum(r.units for r in mine) / days_seen if days_seen else 0.0
        cover = days_of_cover(latest.inventory, avg_daily)
        needed = max(0, math.ceil(target_cover_days * avg_daily)
                     - latest.inventory)
        alerts.append(StockAlert(sku, latest.inventory, avg_daily, cover,
                                 classify_cover(cover), needed))
    order = {"stockout_risk": 0, "slow_moving": 1, "healthy": 2}
    return sorted(alerts, key=lambda a: (order[a.status], a.cover_days))
