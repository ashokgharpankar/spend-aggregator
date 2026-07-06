# Spend Aggregator

A single pane of glass for cloud and SaaS spend. Pulls cost from multiple
billing sources — AWS, GitHub Actions, SaaS tools — normalizes them into one
model, and rolls the numbers up by provider, service, and team.

Runs on deterministic **mock data** out of the box, so you can see the whole
thing work with zero credentials. Swapping in live sources means implementing
one method per provider — the aggregation core never changes.

## Why this exists

In most organizations, spend is scattered: AWS in one console, GitHub Actions
minutes in another, observability and other SaaS tools each with their own
invoice. No one owns the consolidated view, so cost questions get answered late
(at month-end billing) instead of early. This tool consolidates those sources
into one view and one number.

## The design idea

Every billing source reports cost differently. AWS returns dollars by service
over a date range; GitHub reports Actions *minutes* that convert to dollars via
per-runner rates; a SaaS tool might report a flat invoice or per-seat pricing.

The core decision is a **normalized model** — every source maps into the same
shape:

```python
@dataclass(frozen=True)
class SpendRecord:
    provider: str        # "aws" | "github" | "datadog"
    service: str         # "RDS" | "Actions (ubuntu)" | "APM"
    amount_usd: float
    period_start: date
    period_end: date
    team: str | None = None
```

Each source is an **adapter** that returns `list[SpendRecord]`. Adding a new
provider is one new adapter; aggregation, CLI, and API are untouched. This is
the same typed-contract instinct as a well-typed frontend/backend boundary,
applied to heterogeneous billing APIs.

```
adapters (aws / github / saas)  ->  normalized SpendRecords  ->  aggregate  ->  CLI + API + dashboard
```

## Quickstart

```bash
pip install -r requirements-dev.txt

# CLI: printed tables + optional CSV export
python -m spendaggr.cli --days 30 --csv spend.csv

# API + dashboard
uvicorn spendaggr.api:app --reload
# dashboard  -> http://127.0.0.1:8000/
# JSON        -> http://127.0.0.1:8000/api/summary?days=30
# auto docs   -> http://127.0.0.1:8000/docs
```

## Testing

```bash
python -m pytest -q
```

Tests cover model serialization, per-adapter contracts, deterministic mock
output, and the invariant that **every rollup sums back to the grand total**.

## Going live

Each mock adapter has a real counterpart to implement in `fetch()`:

| Adapter        | Live implementation                                             |
| -------------- | --------------------------------------------------------------- |
| `AwsMock`      | `boto3` Cost Explorer `get_cost_and_usage`, grouped by service  |
| `GithubMock`   | Actions API run durations × per-runner `$/minute`               |
| `SaasMock`     | Vendor billing endpoint, or seat count × unit price             |

Keep any real API tokens in environment variables / secrets — never in code.

## Layout

```
spendaggr/
  models.py            # SpendRecord — the normalized shape
  aggregate.py         # provider-agnostic rollups
  cli.py               # table output + CSV export
  api.py               # FastAPI: JSON + dashboard
  adapters/
    base.py            # SpendAdapter contract
    mock.py            # deterministic mock sources
  static/index.html    # dashboard
tests/
  test_spendaggr.py
```

## License

MIT
