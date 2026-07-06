"""Aggregation core.

Provider-agnostic because it only ever sees SpendRecords. Collects records from
every adapter, then rolls them up along the dimensions a FinOps view needs:
by provider, by service, by team.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date

from spendaggr.adapters.base import SpendAdapter
from spendaggr.models import SpendRecord


def collect(
    adapters: list[SpendAdapter], period_start: date, period_end: date
) -> list[SpendRecord]:
    """Pull and flatten spend from all adapters."""
    records: list[SpendRecord] = []
    for adapter in adapters:
        records.extend(adapter.fetch(period_start, period_end))
    return records


def _roll_up(records: list[SpendRecord], key) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for r in records:
        totals[key(r)] += r.amount_usd
    return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))


def by_provider(records: list[SpendRecord]) -> dict[str, float]:
    return _roll_up(records, lambda r: r.provider)


def by_service(records: list[SpendRecord]) -> dict[str, float]:
    return _roll_up(records, lambda r: f"{r.provider}:{r.service}")


def by_team(records: list[SpendRecord]) -> dict[str, float]:
    return _roll_up(records, lambda r: r.team or "unattributed")


def total(records: list[SpendRecord]) -> float:
    return round(sum(r.amount_usd for r in records), 2)


def summary(records: list[SpendRecord]) -> dict:
    """A single object with every rollup, ready for JSON or a dashboard."""
    return {
        "total_usd": total(records),
        "by_provider": {k: round(v, 2) for k, v in by_provider(records).items()},
        "by_service": {k: round(v, 2) for k, v in by_service(records).items()},
        "by_team": {k: round(v, 2) for k, v in by_team(records).items()},
        "record_count": len(records),
    }
