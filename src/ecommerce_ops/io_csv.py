"""CSV loading with row-level validation reporting.

Bad rows are collected, not silently dropped and not fatal: an operator
exporting from a marketplace backend needs to see exactly which lines are
wrong while the good data still loads.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .models import DailyRecord

COLUMNS = ["day", "channel", "sku", "category", "orders", "units",
           "revenue", "cost", "ad_spend", "ad_revenue",
           "impressions", "clicks", "inventory"]
_INT = {"orders", "units", "impressions", "clicks", "inventory"}
_FLOAT = {"revenue", "cost", "ad_spend", "ad_revenue"}


@dataclass
class LoadResult:
    records: list[DailyRecord]
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_rows(rows: list[dict]) -> LoadResult:
    records: list[DailyRecord] = []
    errors: list[str] = []
    for i, row in enumerate(rows, start=2):  # line 1 is the header
        missing = [c for c in COLUMNS if row.get(c) in (None, "")]
        if missing:
            errors.append(f"line {i}: missing {', '.join(missing)}")
            continue
        try:
            kwargs: dict = {}
            for col in COLUMNS:
                raw = str(row[col]).strip()
                if col == "day":
                    kwargs[col] = date.fromisoformat(raw)
                elif col in _INT:
                    kwargs[col] = int(float(raw))
                elif col in _FLOAT:
                    kwargs[col] = float(raw.replace(",", ""))
                else:
                    kwargs[col] = raw
            records.append(DailyRecord(**kwargs))
        except (ValueError, TypeError) as exc:
            errors.append(f"line {i}: {exc}")
    return LoadResult(records, errors)


def load_csv(path: str | Path) -> LoadResult:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            return LoadResult([], ["empty file: no header row"])
        unknown = [c for c in reader.fieldnames if c not in COLUMNS]
        missing = [c for c in COLUMNS if c not in reader.fieldnames]
        result = parse_rows(list(reader))
        if missing:
            result.errors.insert(0, f"missing columns: {', '.join(missing)}")
        if unknown:
            result.errors.append(f"ignored unknown columns: {', '.join(unknown)}")
        return result


def write_csv(records: list[DailyRecord], path: str | Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        for r in records:
            writer.writerow({c: getattr(r, c) for c in COLUMNS})
