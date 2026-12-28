"""Numbers the brief asks for: profit by period, win rate, largest drawdown, results against targets."""
from __future__ import annotations

import math

import pandas as pd

from btb.contracts import Result

DAYS = 252


def summary(equity: pd.Series, cfg: dict) -> dict:
    returns = equity.pct_change().dropna()
    years = (equity.index[-1] - equity.index[0]).days / 365.25     # the NSE trades about 246 days a year, not 252
    fall = equity / equity.cummax() - 1
    excess = returns - cfg["cash_rate"] / DAYS
    spread = returns.std()
    return {
        "start": str(equity.index[0].date()), "end": str(equity.index[-1].date()),
        "total_return": equity.iloc[-1] / equity.iloc[0] - 1,
        "yearly_return": (equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1,
        "volatility": spread * math.sqrt(DAYS),
        "sharpe": excess.mean() / spread * math.sqrt(DAYS) if spread > 0 else 0.0,
        "worst_fall": fall.min(),
        "worst_fall_date": str(fall.idxmin().date()),
    }


def by_period(equity: pd.Series, freq: str = "YE") -> pd.Series:
    """Return for each year ("YE") or month ("ME"), including the first one."""
    ends = equity.resample(freq).last().dropna()
    starts = ends.shift(1).fillna(equity.iloc[0])
    return ends / starts - 1


def trade_stats(result: Result) -> dict:
    t = result.trades
    if t.empty:
        return {"trades": 0, "win_rate": None, "average_win": None, "average_loss": None, "time_invested": float((result.weight > 0).mean())}
    wins, losses = t[t.pnl > 0], t[t.pnl <= 0]
    return {
        "trades": len(t), "win_rate": len(wins) / len(t),
        "average_win": wins.return_on_account.mean() if len(wins) else None,
        "average_loss": losses.return_on_account.mean() if len(losses) else None,
        "time_invested": float((result.weight > 0).mean()),
    }


def against_targets(result: Result, cfg: dict) -> dict:
    risk, months = cfg["risk"], by_period(result.equity, "ME")
    worst = result.trades.return_on_account.min() if len(result.trades) else 0.0
    fall = summary(result.equity, cfg)["worst_fall"]
    return {
        "monthly_target": risk["monthly_target"], "months": len(months), "months_hit": int((months >= risk["monthly_target"]).sum()),
        "average_month": months.mean(),
        "loss_limit_per_trade": risk["max_loss_per_trade"], "worst_trade": worst, "trade_limit_held": bool(worst >= -risk["max_loss_per_trade"]),
        "total_loss_limit": risk["max_total_loss"], "worst_fall": fall, "total_limit_held": bool(fall >= -risk["max_total_loss"]),
    }
