"""SKU segmentation (ABC) and conversion funnel analysis."""
from __future__ import annotations


def abc_classification(sku_revenue: dict[str, float],
                       a_share: float = 0.80,
                       b_share: float = 0.95) -> dict[str, str]:
    """Pareto classes: A = SKUs making the first 80% of revenue, etc."""
    if not 0 < a_share < b_share <= 1:
        raise ValueError("need 0 < a_share < b_share <= 1")
    total = sum(v for v in sku_revenue.values() if v > 0)
    if total == 0:
        return {sku: "C" for sku in sku_revenue}
    out: dict[str, str] = {}
    cumulative = 0.0
    for sku, revenue in sorted(sku_revenue.items(), key=lambda kv: -kv[1]):
        cumulative += max(revenue, 0.0)
        share = cumulative / total
        # The SKU that crosses a boundary belongs to the higher class.
        before = share - max(revenue, 0.0) / total
        out[sku] = "A" if before < a_share - 1e-9 else (
            "B" if before < b_share - 1e-9 else "C")
    return out


def funnel(stages: list[tuple[str, float]]) -> list[dict]:
    """Step and overall conversion for an ordered funnel.

    >>> [s["step_cvr"] for s in funnel([("view", 1000), ("click", 200),
    ...                                 ("order", 20)])]
    [None, 0.2, 0.1]
    """
    if not stages:
        return []
    top = stages[0][1]
    out = []
    prev = None
    for name, value in stages:
        if value < 0:
            raise ValueError("funnel values must be >= 0")
        out.append({
            "stage": name,
            "value": value,
            "step_cvr": (value / prev) if prev else None,
            "overall_cvr": (value / top) if top else None,
            "drop_off": (1 - value / prev) if prev else None,
        })
        prev = value
    return out


def biggest_leak(stages: list[tuple[str, float]]) -> dict | None:
    """The funnel step losing the largest share of its input."""
    steps = [s for s in funnel(stages) if s["drop_off"] is not None]
    return max(steps, key=lambda s: s["drop_off"]) if steps else None
