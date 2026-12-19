"""Typed records for daily ecommerce operations data.

All data handled by this package is generic. The bundled examples and the
synthetic generator use invented numbers only.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class DailyRecord:
    """One day x channel x SKU observation."""

    day: date
    channel: str
    sku: str
    category: str
    orders: int
    units: int
    revenue: float
    cost: float
    ad_spend: float
    ad_revenue: float
    impressions: int
    clicks: int
    inventory: int

    def __post_init__(self) -> None:
        for name in ("orders", "units", "impressions", "clicks", "inventory"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be >= 0")
        for name in ("revenue", "cost", "ad_spend", "ad_revenue"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be >= 0")
        if self.clicks > self.impressions and self.impressions:
            raise ValueError("clicks cannot exceed impressions")

    @property
    def aov(self) -> float:
        """Average order value; 0 when there are no orders."""
        return self.revenue / self.orders if self.orders else 0.0

    @property
    def gross_profit(self) -> float:
        return self.revenue - self.cost

    @property
    def ad_roi(self) -> float | None:
        """Attributed revenue per unit of ad spend (None if no spend)."""
        return self.ad_revenue / self.ad_spend if self.ad_spend else None
