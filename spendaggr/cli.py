"""Command-line interface: printed tables + CSV export."""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date, timedelta

from spendaggr.adapters.mock import default_adapters
from spendaggr import aggregate


def _print_table(title: str, rows: dict[str, float], total: float) -> None:
    print(f"\n{title}")
    print("-" * 48)
    for name, amount in rows.items():
        share = (amount / total * 100) if total else 0
        print(f"  {name:<32} ${amount:>10,.2f}  {share:5.1f}%")
    print("-" * 48)


def _export_csv(records, path: str) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["provider", "service", "amount_usd",
                        "period_start", "period_end", "team"],
        )
        writer.writeheader()
        for r in records:
            writer.writerow(r.to_dict())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Multi-cloud spend aggregator")
    parser.add_argument("--days", type=int, default=30,
                        help="Look-back window in days (default 30)")
    parser.add_argument("--csv", metavar="PATH",
                        help="Export raw records to a CSV file")
    args = parser.parse_args(argv)

    end = date.today()
    start = end - timedelta(days=args.days)

    records = aggregate.collect(default_adapters(), start, end)
    s = aggregate.summary(records)

    print(f"\nSpend summary  {start} -> {end}")
    print(f"TOTAL: ${s['total_usd']:,.2f}  across {s['record_count']} line items")
    _print_table("By provider", s["by_provider"], s["total_usd"])
    _print_table("By service", s["by_service"], s["total_usd"])
    _print_table("By team", s["by_team"], s["total_usd"])

    if args.csv:
        _export_csv(records, args.csv)
        print(f"\nWrote {len(records)} records to {args.csv}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
