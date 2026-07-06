"""Mock adapters.

These simulate what real provider APIs return, so the whole aggregator can be
built and tested without credentials. Each one is deliberately shaped like its
real counterpart, so swapping in the live version later means implementing
fetch() with a real API call and returning the same SpendRecords.

Real-adapter notes for later:
  - AwsAdapter    -> boto3 ce.get_cost_and_usage(...) grouped by SERVICE
  - GithubAdapter -> Actions API run durations * per-runner $/minute rate
  - SaasAdapter   -> vendor billing endpoint or seat count * unit price
"""
from __future__ import annotations

import random
from datetime import date

from spendaggr.adapters.base import SpendAdapter
from spendaggr.models import SpendRecord


class AwsMockAdapter(SpendAdapter):
    provider = "aws"

    def fetch(self, period_start: date, period_end: date) -> list[SpendRecord]:
        rng = random.Random("aws")  # deterministic so tests/demos are stable
        services = {
            "RDS": (1800, 2600),
            "ECS Fargate": (900, 1500),
            "CloudFront": (200, 500),
            "S3": (80, 200),
            "Data Transfer": (150, 400),
        }
        teams = ["news", "sports", "platform"]
        records = []
        for service, (lo, hi) in services.items():
            records.append(
                SpendRecord(
                    provider=self.provider,
                    service=service,
                    amount_usd=round(rng.uniform(lo, hi), 2),
                    period_start=period_start,
                    period_end=period_end,
                    team=rng.choice(teams),
                )
            )
        return records


class GithubMockAdapter(SpendAdapter):
    provider = "github"

    # Actions bills per runner-minute; these mirror GitHub's public rates.
    RATE_PER_MIN = {"ubuntu": 0.008, "windows": 0.016, "macos": 0.08}

    def fetch(self, period_start: date, period_end: date) -> list[SpendRecord]:
        rng = random.Random("github")
        minutes = {"ubuntu": (40000, 60000), "windows": (5000, 9000), "macos": (800, 1500)}
        teams = ["news", "sports", "platform"]
        records = []
        for runner, (lo, hi) in minutes.items():
            used = rng.uniform(lo, hi)
            records.append(
                SpendRecord(
                    provider=self.provider,
                    service=f"Actions ({runner})",
                    amount_usd=round(used * self.RATE_PER_MIN[runner], 2),
                    period_start=period_start,
                    period_end=period_end,
                    team=rng.choice(teams),
                )
            )
        return records


class SaasMockAdapter(SpendAdapter):
    provider = "datadog"

    def fetch(self, period_start: date, period_end: date) -> list[SpendRecord]:
        rng = random.Random("saas")
        products = {"APM": (600, 900), "Log Management": (400, 1200), "Synthetics": (100, 300)}
        records = []
        for product, (lo, hi) in products.items():
            records.append(
                SpendRecord(
                    provider=self.provider,
                    service=product,
                    amount_usd=round(rng.uniform(lo, hi), 2),
                    period_start=period_start,
                    period_end=period_end,
                    team="platform",
                )
            )
        return records


def default_adapters() -> list[SpendAdapter]:
    """The set of adapters used by the CLI and API in mock mode."""
    return [AwsMockAdapter(), GithubMockAdapter(), SaasMockAdapter()]
