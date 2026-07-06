"""Canonical spend model.

Every billing source — no matter how differently it reports cost — normalizes
into a SpendRecord. This is the design decision that makes the aggregator work:
one common shape means aggregation, filtering, and reporting are provider-agnostic.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date


@dataclass(frozen=True)
class SpendRecord:
    """A single unit of normalized spend.

    Attributes:
        provider:     Source system, e.g. "aws", "github", "datadog".
        service:      What the money was spent on, e.g. "RDS", "Actions".
        amount_usd:   Cost in US dollars for the period.
        period_start: Inclusive start of the billing period.
        period_end:   Inclusive end of the billing period.
        team:         Optional team/product attribution (for chargeback).
    """

    provider: str
    service: str
    amount_usd: float
    period_start: date
    period_end: date
    team: str | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["period_start"] = self.period_start.isoformat()
        d["period_end"] = self.period_end.isoformat()
        return d
