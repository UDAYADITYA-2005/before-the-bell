"""Five factors. Each turns one number into a vote: +1 for, -1 against, 0 neutral.

The one rule: the vote for day t uses only what was known at the close of day t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from btb.contracts import Market, Signals


def compute_signals(market: Market, cfg: dict) -> Signals:
    votes, readings = {}, {}
    for name, factor in FACTORS.items():
        settings = cfg["factors"][name]
        if settings["enabled"]:
            readings[name], votes[name] = factor(market, settings)
    days = market.close.index
    return Signals(
        votes=pd.DataFrame(votes, index=days).fillna(0).astype(int),
        readings=pd.DataFrame(readings, index=days),
    )


def trend(market: Market, s: dict):
    """Price against its long average. Above means buyers have been in control."""
    gap = market.close / market.close.rolling(s["window"]).mean() - 1
    return gap, np.sign(gap)


def momentum(market: Market, s: dict):
    """Six-month return, skipping the last week, which often snaps back."""
    past = market.close.shift(s["skip"]) / market.close.shift(s["window"]) - 1
    return past, np.sign(past)


def fear(market: Market, s: dict):
    """Where the volatility index stands within its own past year (0 calm, 1 alarmed)."""
    rank = market.fear.rolling(s["window"], min_periods=s["window"] // 2).rank(pct=True)
    rank = _last_known(rank, market.close.index)
    return rank, _low_is_good(rank, s)


def world(market: Market, s: dict):
    """S&P 500 against its average. The US closes after India, so use the day before."""
    gap = market.world / market.world.rolling(s["window"]).mean() - 1
    gap = _last_known(gap, market.close.index, strictly_before=True)
    return gap, np.sign(gap)


def contagion(market: Market, s: dict):
    """Our own factor. Crashes spread like an illness, so count how many countries are sick.

    A country is sick when its market is below its own long average.
    """
    average = market.countries.rolling(s["window"]).mean()
    known = average.notna().sum(axis=1)
    sick = (market.countries < average).sum(axis=1)
    share = _last_known((sick / known).where(known > 0), market.close.index, strictly_before=True)
    return share, _low_is_good(share, s)


FACTORS = {"trend": trend, "momentum": momentum, "fear": fear, "world": world, "contagion": contagion}


def _low_is_good(reading: pd.Series, s: dict) -> pd.Series:
    vote = pd.Series(0.0, index=reading.index)
    vote[reading < s["calm_below"]] = 1
    vote[reading > s["alarm_above"]] = -1
    return vote


def _last_known(series: pd.Series, days: pd.DatetimeIndex, strictly_before: bool = False) -> pd.Series:
    """The newest value available on each day, without ever looking ahead."""
    left = pd.DataFrame({"day": days.as_unit("ns")})
    clean = series.dropna()
    right = pd.DataFrame({"day": clean.index.as_unit("ns"), "value": clean.to_numpy()})
    found = pd.merge_asof(left, right, on="day", allow_exact_matches=not strictly_before)
    return pd.Series(found["value"].to_numpy(), index=days)
