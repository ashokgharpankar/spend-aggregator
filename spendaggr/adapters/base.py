"""Adapter contract.

Each billing source implements SpendAdapter.fetch() and returns a list of
normalized SpendRecords. Adding a new provider = writing one adapter; nothing
in the aggregation core changes. This is the plug-in architecture that makes
the tool extensible.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from spendaggr.models import SpendRecord


class SpendAdapter(ABC):
    """Base class every provider adapter inherits from."""

    #: Short provider identifier, e.g. "aws". Set on each subclass.
    provider: str = "unknown"

    @abstractmethod
    def fetch(self, period_start: date, period_end: date) -> list[SpendRecord]:
        """Return normalized spend for the given inclusive date range."""
        raise NotImplementedError
