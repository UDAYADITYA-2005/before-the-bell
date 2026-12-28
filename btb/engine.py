"""The backtest. One loop, one day at a time.

Timing: decide after the close of day t, trade at the close of day t+1.
Opening prices are never used, because Yahoo's opens for this fund are unreliable.
"""
from __future__ import annotations

import math

import pandas as pd

from btb.contracts import Decision, Market, Result, Signals
from btb.decide import decide

DAYS = 252


def position_size(close: pd.Series, cfg: dict) -> pd.Series:
    """Share of the account to invest: smaller when markets are jumpy, capped by the loss limit."""
    risk = cfg["risk"]
    volatility = close.pct_change().rolling(risk["vol_window"]).std() * math.sqrt(DAYS)
    cap = min(1.0, risk["max_loss_per_trade"] / risk["stop"])
    return (risk["target_vol"] / volatility).clip(upper=cap).fillna(0.0)


def run_backtest(market: Market, signals: Signals, cfg: dict, start: str | None = None, end: str | None = None) -> Result:
    price = market.close.loc[start:end]
    size = position_size(market.close, cfg)
    risk, fee, interest = cfg["risk"], cfg["costs"]["per_side"], cfg["cash_rate"] / DAYS

    cash, units, entry, order = float(cfg["capital"]), 0, None, None
    peak, cooldown = cash, 0
    equity, weight, decisions, trades, events = [], [], [], [], []

    for i, (day, p) in enumerate(price.items()):
        if i > 0:
            cash *= 1 + interest

        # 1. Carry out yesterday's order at today's close.
        if order and order["action"] == "BUY":
            account = cash
            units = math.floor(order["size"] * account / (p * (1 + fee)))
            cash -= units * p * (1 + fee)
            entry = {"day": day, "price": p, "account": account, "paid": units * p * (1 + fee)} if units else None
        elif order and order["action"] == "SELL":
            received = units * p * (1 - fee)
            cash += received
            pnl = received - entry["paid"]
            trades.append({"entry_date": entry["day"], "entry_price": entry["price"], "exit_date": day, "exit_price": p,
                           "units": units, "pnl": pnl, "return_on_account": pnl / entry["account"], "exit_reason": order["why"]})
            units, entry = 0, None
        order = None

        value = cash + units * p
        peak = max(peak, value)

        # 2. Limits come first, then the votes.
        row_votes = signals.votes.loc[day]
        net = int(row_votes.sum())
        if cooldown > 0:
            cooldown -= 1
            decision = Decision("STAY OUT", net, f"STAY OUT: cooling off for {cooldown + 1} more trading days after a limit was hit.")
        elif value <= peak * (1 - risk["max_total_loss"]):
            decision = _limit_hit("total loss limit", f"the account is {1 - value / peak:.1%} below its highest point", units, net, day, events)
            cooldown, peak = risk["cooldown_days"], value
        elif units and p <= entry["price"] * (1 - risk["stop"]):
            decision = _limit_hit("stop", f"the close is {1 - p / entry['price']:.1%} below the entry price", units, net, day, events)
            cooldown = risk["cooldown_days"]
        else:
            decision = decide(row_votes, signals.readings.loc[day], units > 0, cfg)

        if decision.action == "BUY":
            order = {"action": "BUY", "size": size.loc[day]}
        elif decision.action == "SELL":
            order = {"action": "SELL", "why": events[-1]["type"] if events and events[-1]["day"] == day else "votes"}

        equity.append(value)
        weight.append(units * p / value)
        decisions.append({"action": decision.action, "net_votes": decision.net_votes, "size": size.loc[day], "reason": decision.reason})

    days = price.index
    columns = ["entry_date", "entry_price", "exit_date", "exit_price", "units", "pnl", "return_on_account", "exit_reason"]
    return Result(pd.Series(equity, days, name="equity"), pd.Series(weight, days, name="weight"),
                  pd.DataFrame(decisions, index=days), pd.DataFrame(trades, columns=columns), events)


def _limit_hit(kind: str, why: str, units: int, net: int, day, events: list) -> Decision:
    events.append({"day": day, "type": kind, "detail": why})
    action = "SELL" if units else "STAY OUT"
    return Decision(action, net, f"{action}: {kind} hit, {why}.")
