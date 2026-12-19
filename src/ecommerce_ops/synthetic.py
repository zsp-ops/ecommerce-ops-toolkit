"""Deterministic synthetic data generator.

Used for demos and tests so the project never ships anyone's real numbers.
Same seed -> same dataset, on every machine.
"""
from __future__ import annotations

import random
from datetime import date, timedelta

from .models import DailyRecord

_CATALOG = [
    # sku, category, base price, base daily units, margin
    ("SKU-A01", "supplements", 199.0, 420, 0.55),
    ("SKU-A02", "supplements", 149.0, 260, 0.50),
    ("SKU-B01", "personal-care", 89.0, 510, 0.45),
    ("SKU-B02", "personal-care", 129.0, 180, 0.48),
    ("SKU-C01", "home", 259.0, 95, 0.42),
    ("SKU-C02", "home", 79.0, 640, 0.38),
]
_CHANNELS = [("storefront-a", 0.62, 0.11), ("storefront-b", 0.38, 0.14)]


def generate(days: int = 31, seed: int = 42,
             start: date = date(2026, 1, 1)) -> list[DailyRecord]:
    rng = random.Random(seed)
    stock = {sku: int(base * rng.uniform(18, 70))
             for sku, _, _, base, _ in _CATALOG}
    records = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        weekend = 1.18 if day.weekday() >= 5 else 1.0
        campaign = 2.1 if offset in (10, 11) else 1.0  # synthetic promo spike
        for sku, category, price, base_units, margin in _CATALOG:
            if stock[sku] < base_units * 10:  # replenishment shipment
                stock[sku] += int(base_units * rng.uniform(20, 35))
            for channel, share, fee in _CHANNELS:
                units = max(0, round(base_units * share * weekend * campaign
                                     * rng.uniform(0.82, 1.18)))
                orders = max(0, round(units / rng.uniform(1.05, 1.35)))
                revenue = round(units * price * rng.uniform(0.94, 1.0), 2)
                ad_spend = round(revenue * fee * rng.uniform(0.8, 1.25), 2)
                clicks = int(ad_spend / rng.uniform(1.8, 3.2)) if ad_spend else 0
                impressions = int(clicks / rng.uniform(0.02, 0.05)) if clicks else 0
                stock[sku] = max(0, stock[sku] - units)
                records.append(DailyRecord(
                    day=day, channel=channel, sku=sku, category=category,
                    orders=orders, units=units, revenue=revenue,
                    cost=round(revenue * (1 - margin), 2),
                    ad_spend=ad_spend,
                    ad_revenue=round(ad_spend * rng.uniform(2.2, 4.6), 2),
                    impressions=impressions, clicks=clicks,
                    inventory=stock[sku]))
    return records
