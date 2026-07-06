from datetime import date

import pytest

from spendaggr.models import SpendRecord
from spendaggr.adapters.mock import (
    AwsMockAdapter, GithubMockAdapter, SaasMockAdapter, default_adapters,
)
from spendaggr import aggregate

START = date(2025, 1, 1)
END = date(2025, 1, 31)


def test_record_serializes_dates_to_iso():
    r = SpendRecord("aws", "RDS", 100.0, START, END, team="news")
    d = r.to_dict()
    assert d["period_start"] == "2025-01-01"
    assert d["period_end"] == "2025-01-31"
    assert d["amount_usd"] == 100.0


@pytest.mark.parametrize("adapter", [AwsMockAdapter(), GithubMockAdapter(), SaasMockAdapter()])
def test_adapters_return_records_with_correct_provider(adapter):
    records = adapter.fetch(START, END)
    assert records, "adapter returned no records"
    assert all(isinstance(r, SpendRecord) for r in records)
    assert all(r.provider == adapter.provider for r in records)
    assert all(r.amount_usd > 0 for r in records)


def test_mock_adapters_are_deterministic():
    a = AwsMockAdapter().fetch(START, END)
    b = AwsMockAdapter().fetch(START, END)
    assert [r.amount_usd for r in a] == [r.amount_usd for r in b]


def test_github_rate_math():
    records = GithubMockAdapter().fetch(START, END)
    # every Actions line should be non-trivial given the minute ranges
    assert all(r.amount_usd > 5 for r in records)


def test_total_sums_all_records():
    records = [
        SpendRecord("aws", "RDS", 100.0, START, END),
        SpendRecord("github", "Actions", 50.0, START, END),
    ]
    assert aggregate.total(records) == 150.0


def test_rollups_sum_to_total():
    records = aggregate.collect(default_adapters(), START, END)
    total = aggregate.total(records)
    assert round(sum(aggregate.by_provider(records).values()), 2) == total
    assert round(sum(aggregate.by_team(records).values()), 2) == total
    assert round(sum(aggregate.by_service(records).values()), 2) == total


def test_by_provider_is_sorted_descending():
    records = aggregate.collect(default_adapters(), START, END)
    values = list(aggregate.by_provider(records).values())
    assert values == sorted(values, reverse=True)


def test_summary_shape():
    records = aggregate.collect(default_adapters(), START, END)
    s = aggregate.summary(records)
    assert set(s) == {"total_usd", "by_provider", "by_service", "by_team", "record_count"}
    assert s["record_count"] == len(records)
    assert "aws" in s["by_provider"]
