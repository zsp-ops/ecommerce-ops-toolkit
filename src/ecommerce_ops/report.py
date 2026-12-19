"""Operator reports: Markdown for chat/docs, self-contained HTML dashboard.

The HTML output has zero external dependencies (inline CSS + inline SVG),
so it can be emailed or archived and still render identically years later.
"""
from __future__ import annotations

import html
import math

from .anomaly import detect_anomalies
from .forecast import blended_forecast, pace_to_target
from .inventory import stock_alerts
from .metrics import aggregate, by_category, by_channel, by_sku, daily_revenue
from .models import DailyRecord
from .segmentation import abc_classification


def _money(v: float | None) -> str:
    return "-" if v is None else f"{v:,.0f}"


def _pct(v: float | None) -> str:
    return "-" if v is None else f"{v * 100:.1f}%"


def _ratio(v: float | None) -> str:
    return "-" if v is None else f"{v:.2f}"


def _analysis(records: list[DailyRecord], target: float | None,
              prior_elapsed_share: float, decay: float) -> dict:
    total = aggregate(records)
    daily = daily_revenue(records)
    values = [v for _, v in daily]
    anomalies = detect_anomalies(values)
    result = {
        "total": total, "daily": daily, "anomalies": anomalies,
        "channels": by_channel(records), "categories": by_category(records),
        "alerts": stock_alerts(records),
        "abc": abc_classification(
            {sku: k["revenue"] for sku, k in by_sku(records).items()}),
        "forecast": None, "pace": None,
    }
    if values:
        days_in_month = 31
        remaining = max(days_in_month - len(values), 0)
        result["forecast"] = blended_forecast(
            total["revenue"], values, remaining, prior_elapsed_share, decay)
        if target:
            recent = values[-7:]
            result["pace"] = pace_to_target(
                target, total["revenue"], remaining,
                recent_daily=sum(recent) / len(recent))
    return result


def markdown_report(records: list[DailyRecord], target: float | None = None,
                    prior_elapsed_share: float = 0.55,
                    decay: float = 0.95) -> str:
    a = _analysis(records, target, prior_elapsed_share, decay)
    t = a["total"]
    lines = [
        "# Ecommerce operations report",
        "",
        f"Revenue **{_money(t['revenue'])}** · orders {t['orders']:,} · "
        f"AOV {_money(t['aov'])} · gross margin {_pct(t['gross_margin'])} · "
        f"ad ROI {_ratio(t['ad_roi'])} · fee ratio {_pct(t['fee_ratio'])}",
        "",
        "## By channel",
        "",
        "| Channel | Revenue | Share | Ad ROI | Fee ratio | Margin |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, k in a["channels"].items():
        share = k["revenue"] / t["revenue"] if t["revenue"] else None
        lines.append(f"| {name} | {_money(k['revenue'])} | {_pct(share)} | "
                     f"{_ratio(k['ad_roi'])} | {_pct(k['fee_ratio'])} | "
                     f"{_pct(k['gross_margin'])} |")
    lines += ["", "## By category", "",
              "| Category | Revenue | Ad ROI | Margin |", "|---|---:|---:|---:|"]
    for name, k in a["categories"].items():
        lines.append(f"| {name} | {_money(k['revenue'])} | "
                     f"{_ratio(k['ad_roi'])} | {_pct(k['gross_margin'])} |")
    f = a["forecast"]
    if f:
        lines += ["", "## Month forecast (two-method blend)", "",
                  f"- Rhythm method: {_money(f.rhythm)}",
                  f"- Trend method: {_money(f.trend)} "
                  f"(recent daily used: {_money(f.recent_daily_used)})",
                  f"- **Blended: {_money(f.blended)}** "
                  f"(method spread {_pct(f.spread)})"]
    p = a["pace"]
    if p:
        lines += ["", "## Pace to target", "",
                  f"- Completion {_pct(p.completion)} of {_money(p.target)}; "
                  f"remaining {_money(p.remaining_amount)} over "
                  f"{p.remaining_days} days = **{_money(p.required_daily)}/day** "
                  f"({'on track' if p.on_track else 'behind pace'})"]
    if a["anomalies"]:
        lines += ["", "## Anomalous days (median/MAD)", ""]
        for an in a["anomalies"]:
            day = a["daily"][an.index][0]
            lines.append(f"- {day}: {_money(an.value)} ({an.direction}, "
                         f"modified z {an.modified_z:.1f})")
    flagged = [x for x in a["alerts"] if x.status != "healthy"]
    lines += ["", "## Inventory alerts", ""]
    if flagged:
        for x in flagged:
            cover = "inf" if math.isinf(x.cover_days) else f"{x.cover_days:.0f}d"
            lines.append(f"- {x.sku}: {x.status}, cover {cover}, "
                         f"stock {x.stock:,}, reorder {x.reorder_units:,}")
    else:
        lines.append("- All SKUs within healthy cover (15-60 days).")
    lines += ["", "## SKU classes (ABC)", "",
              ", ".join(f"{sku}={cls}" for sku, cls in sorted(a["abc"].items())),
              ""]
    return "\n".join(lines)


def _svg_bars(daily: list[tuple[str, float]], width: int = 880,
              height: int = 220) -> str:
    if not daily:
        return ""
    peak = max(v for _, v in daily) or 1
    step = width / len(daily)
    bars = []
    for i, (day, value) in enumerate(daily):
        h = max(2.0, value / peak * (height - 30))
        bars.append(
            f'<rect x="{i * step + 1:.1f}" y="{height - h:.1f}" '
            f'width="{max(step - 2, 1):.1f}" height="{h:.1f}" rx="2" '
            f'fill="#2563eb"><title>{html.escape(day)}: {value:,.0f}</title></rect>')
    return (f'<svg viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="Daily revenue">{"".join(bars)}</svg>')


def html_report(records: list[DailyRecord], target: float | None = None,
                prior_elapsed_share: float = 0.55,
                decay: float = 0.95) -> str:
    a = _analysis(records, target, prior_elapsed_share, decay)
    t, f, p = a["total"], a["forecast"], a["pace"]
    cards = [("Revenue", _money(t["revenue"])), ("Orders", f"{t['orders']:,}"),
             ("AOV", _money(t["aov"])), ("Gross margin", _pct(t["gross_margin"])),
             ("Ad ROI", _ratio(t["ad_roi"])), ("Fee ratio", _pct(t["fee_ratio"]))]
    if f:
        cards.append(("Month forecast", _money(f.blended)))
    if p:
        cards.append(("Required / day", _money(p.required_daily)))
    card_html = "".join(
        f'<div class="card"><div class="label">{html.escape(k)}</div>'
        f'<div class="value">{html.escape(v)}</div></div>' for k, v in cards)
    rows = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{_money(k['revenue'])}</td>"
        f"<td>{_ratio(k['ad_roi'])}</td><td>{_pct(k['fee_ratio'])}</td>"
        f"<td>{_pct(k['gross_margin'])}</td></tr>"
        for name, k in a["channels"].items())
    alerts = "".join(
        f"<li>{html.escape(x.sku)}: {x.status} "
        f"({'inf' if math.isinf(x.cover_days) else format(x.cover_days, '.0f') + 'd'}"
        f" cover)</li>"
        for x in a["alerts"] if x.status != "healthy") or "<li>None</li>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ecommerce operations report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:960px;
padding:0 1rem;color:#111827;background:#f9fafb}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
gap:1rem}} .card{{background:#fff;border:1px solid #e5e7eb;border-radius:12px;
padding:1rem}} .label{{color:#6b7280;font-size:.85rem}}
.value{{font-size:1.6rem;font-weight:700}} table{{width:100%;
border-collapse:collapse;background:#fff}} td,th{{padding:.5rem .75rem;
border-bottom:1px solid #e5e7eb;text-align:right}} td:first-child,
th:first-child{{text-align:left}} svg{{width:100%;height:auto;background:#fff;
border:1px solid #e5e7eb;border-radius:12px}}
</style></head><body>
<h1>Ecommerce operations report</h1>
<div class="cards">{card_html}</div>
<h2>Daily revenue</h2>{_svg_bars(a["daily"])}
<h2>By channel</h2>
<table><tr><th>Channel</th><th>Revenue</th><th>Ad ROI</th>
<th>Fee ratio</th><th>Margin</th></tr>{rows}</table>
<h2>Inventory alerts</h2><ul>{alerts}</ul>
<p><small>Generated by ecommerce-ops-toolkit. Demo data is synthetic.</small></p>
</body></html>"""
