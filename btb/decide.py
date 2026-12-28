"""Turn five votes into one decision, with the reason in plain English."""
from __future__ import annotations

import pandas as pd

from btb.contracts import Decision


def decide(votes: pd.Series, readings: pd.Series, in_market: bool, cfg: dict) -> Decision:
    net = int(votes.sum())
    rules = cfg["decision"]
    if in_market:
        action = "SELL" if net <= rules["sell_votes"] else "HOLD"
    else:
        action = "BUY" if net >= rules["buy_votes"] else "STAY OUT"
    return Decision(action, net, _reason(action, votes, readings, cfg))


def _reason(action: str, votes: pd.Series, readings: pd.Series, cfg: dict) -> str:
    groups = [("For", 1), ("Against", -1), ("Neutral", 0)]
    parts = []
    for label, value in groups:
        names = [n for n in votes.index if votes[n] == value]
        if names:
            parts.append(f"{label}: " + "; ".join(_describe(n, readings[n], cfg) for n in names) + ".")
    return f"{action}: {int((votes > 0).sum())} for, {int((votes < 0).sum())} against. " + " ".join(parts)


def _describe(name: str, x: float, cfg: dict) -> str:
    if pd.isna(x):
        return f"{name} (not enough history)"
    s = cfg["factors"][name]
    side = "above" if x >= 0 else "below"
    return {
        "trend": lambda: f"trend (price {abs(x):.1%} {side} its {s['window']}-day average)",
        "momentum": lambda: f"momentum ({x:+.1%} over six months)",
        "fear": lambda: f"fear (volatility index higher than {x:.0%} of the past year)",
        "world": lambda: f"world (S&P 500 {abs(x):.1%} {side} its {s['window']}-day average)",
        "contagion": lambda: f"contagion ({x:.0%} of country markets below their {s['window']}-day average)",
    }[name]()
