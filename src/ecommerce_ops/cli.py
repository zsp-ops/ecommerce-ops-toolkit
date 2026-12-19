"""Command line interface.

Examples:
    ecommerce-ops demo --days 31 --out report.html
    ecommerce-ops validate sales.csv
    ecommerce-ops report sales.csv --target 5000000 --format html -o r.html
    ecommerce-ops forecast --mtd 3200000 --daily 210000,198000,205000 \\
        --remaining 13 --prior-share 0.55
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .forecast import blended_forecast, pace_to_target
from .io_csv import load_csv, write_csv
from .report import html_report, markdown_report
from .synthetic import generate


def _emit(text: str, out: str | None) -> None:
    if out:
        Path(out).write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    else:
        print(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ecommerce-ops")
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="report on synthetic data")
    demo.add_argument("--days", type=int, default=31)
    demo.add_argument("--seed", type=int, default=42)
    demo.add_argument("--target", type=float)
    demo.add_argument("--format", choices=["md", "html"], default="md")
    demo.add_argument("--csv", help="also write the synthetic CSV here")
    demo.add_argument("-o", "--out")

    val = sub.add_parser("validate", help="validate a CSV export")
    val.add_argument("csv")

    rep = sub.add_parser("report", help="report on a CSV export")
    rep.add_argument("csv")
    rep.add_argument("--target", type=float)
    rep.add_argument("--prior-share", type=float, default=0.55)
    rep.add_argument("--decay", type=float, default=0.95)
    rep.add_argument("--format", choices=["md", "html"], default="md")
    rep.add_argument("-o", "--out")

    fc = sub.add_parser("forecast", help="two-method month forecast as JSON")
    fc.add_argument("--mtd", type=float, required=True)
    fc.add_argument("--daily", required=True,
                    help="comma-separated recent daily revenue")
    fc.add_argument("--remaining", type=int, required=True)
    fc.add_argument("--prior-share", type=float, required=True)
    fc.add_argument("--decay", type=float, default=0.95)
    fc.add_argument("--target", type=float)

    args = parser.parse_args(argv)

    if args.command == "demo":
        records = generate(days=args.days, seed=args.seed)
        if args.csv:
            write_csv(records, args.csv)
        text = (html_report(records, args.target) if args.format == "html"
                else markdown_report(records, args.target))
        _emit(text, args.out)
        return 0

    if args.command == "validate":
        result = load_csv(args.csv)
        print(f"{len(result.records)} valid rows, {len(result.errors)} problems")
        for error in result.errors:
            print(f"  {error}")
        return 0 if result.ok else 1

    if args.command == "report":
        result = load_csv(args.csv)
        for error in result.errors:
            print(f"warning: {error}", file=sys.stderr)
        if not result.records:
            print("no valid rows", file=sys.stderr)
            return 1
        text = (html_report(result.records, args.target,
                            args.prior_share, args.decay)
                if args.format == "html" else
                markdown_report(result.records, args.target,
                                args.prior_share, args.decay))
        _emit(text, args.out)
        return 0

    if args.command == "forecast":
        daily = [float(x) for x in args.daily.split(",") if x.strip()]
        forecast = blended_forecast(args.mtd, daily, args.remaining,
                                    args.prior_share, args.decay)
        payload = {"forecast": asdict(forecast), "spread": forecast.spread}
        if args.target:
            recent = sum(daily[-7:]) / len(daily[-7:])
            payload["pace"] = asdict(pace_to_target(
                args.target, args.mtd, args.remaining, recent))
        print(json.dumps(payload, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
