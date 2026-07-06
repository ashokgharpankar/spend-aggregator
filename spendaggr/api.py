"""FastAPI service.

Exposes the same aggregation as JSON (auto-documented at /docs) and serves a
single-page dashboard at /. Pydantic response models give typed contracts —
the same typed-contract instinct as the frontend, now on the backend.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from spendaggr.adapters.mock import default_adapters
from spendaggr import aggregate

app = FastAPI(title="Spend Aggregator", version="0.1.0")

_STATIC = Path(__file__).parent / "static"


class SummaryResponse(BaseModel):
    period_start: date
    period_end: date
    total_usd: float
    record_count: int
    by_provider: dict[str, float]
    by_service: dict[str, float]
    by_team: dict[str, float]


@app.get("/api/summary", response_model=SummaryResponse)
def get_summary(days: int = Query(30, ge=1, le=365)) -> SummaryResponse:
    end = date.today()
    start = end - timedelta(days=days)
    records = aggregate.collect(default_adapters(), start, end)
    s = aggregate.summary(records)
    return SummaryResponse(
        period_start=start,
        period_end=end,
        total_usd=s["total_usd"],
        record_count=s["record_count"],
        by_provider=s["by_provider"],
        by_service=s["by_service"],
        by_team=s["by_team"],
    )


@app.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    return (_STATIC / "index.html").read_text()
