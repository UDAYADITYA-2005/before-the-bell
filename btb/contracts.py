"""Shared shapes. Every module talks to the others only through these.

Do not change this file without updating SPEC.md and every module that uses it.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass(frozen=True)
class Market:
    """Everything the system is allowed to look at. All dates are plain days."""

    close: pd.Series                 # the product's closing price, trading days only
    fear: pd.Series | None = None    # volatility index close, its own calendar
    world: pd.Series | None = None   # S&P 500 close, US calendar
    countries: pd.DataFrame | None = None  # closes of ten country funds, one column each, US calendar


@dataclass(frozen=True)
class Signals:
    """What the factors said each day."""

    votes: pd.DataFrame      # one column per enabled factor, values -1, 0 or +1
    readings: pd.DataFrame   # same shape, the raw number behind each vote


@dataclass(frozen=True)
class Decision:
    action: str              # BUY, SELL, HOLD or STAY OUT
    net_votes: int
    reason: str              # one plain-English sentence


@dataclass
class Result:
    """What one backtest produced."""

    equity: pd.Series        # account value in rupees at each close
    weight: pd.Series        # share of the account invested, after each close
    decisions: pd.DataFrame  # one row a day: action, net_votes, reason
    trades: pd.DataFrame     # one row per finished trade
    events: list[dict] = field(default_factory=list)  # stops and limit hits
