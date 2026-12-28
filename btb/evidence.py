"""Is it skill, luck, or just holding less? Six checks, all on results the engine already produced."""
from __future__ import annotations

import copy
import math
from statistics import NormalDist

import numpy as np
import pandas as pd

from btb.contracts import Market, Result
from btb.engine import run_backtest
from btb.factors import compute_signals
from btb.metrics import summary

DAYS = 252


def held_weight(result: Result) -> pd.Series:
    """Share invested *during* each day: what we held after the previous close."""
    return result.weight.shift(1).fillna(0.0)


def equal_exposure(market: Market, result: Result, cfg: dict) -> pd.Series:
    """The fair rival: hold the same average amount every day, with no timing at all."""
    share = held_weight(result).mean()
    moves = market.close.pct_change().reindex(result.equity.index).fillna(0.0)
    daily = share * moves + (1 - share) * cfg["cash_rate"] / DAYS
    daily.iloc[0] = 0.0
    return cfg["capital"] * (1 + daily).cumprod()


def hold_everything(market: Market, result: Result, cfg: dict) -> pd.Series:
    price = market.close.reindex(result.equity.index)
    return cfg["capital"] * price / price.iloc[0]


def insurance_price(market: Market, result: Result, cfg: dict) -> dict:
    """What the timing costs in a normal year, and what it saves in the worst fall."""
    rules, rival = summary(result.equity, cfg), summary(equal_exposure(market, result, cfg), cfg)
    return {
        "average_invested": float(held_weight(result).mean()),
        "yearly_cost": float(rival["yearly_return"] - rules["yearly_return"]),
        "worst_fall_rules": float(rules["worst_fall"]), "worst_fall_equal": float(rival["worst_fall"]),
        "fall_avoided": float(rules["worst_fall"] - rival["worst_fall"]),
    }


def luck_test(market: Market, result: Result, cfg: dict) -> dict:
    """Keep our positions but slide them to random dates. How often does chance do as well?"""
    moves = market.close.pct_change().reindex(result.equity.index).fillna(0.0).to_numpy()
    held = held_weight(result).to_numpy()
    fee, cash = cfg["costs"]["per_side"], cfg["cash_rate"] / DAYS
    rng = np.random.default_rng(cfg["evidence"]["seed"])

    def score(w: np.ndarray) -> tuple[float, float]:
        daily = w * moves + (1 - w) * cash - np.abs(np.diff(w, prepend=w[0])) * fee
        account = np.cumprod(1 + daily)
        return account[-1], (account / np.maximum.accumulate(account) - 1).min()

    ours = score(held)
    shifts = rng.integers(20, len(held) - 20, cfg["evidence"]["luck_runs"])
    random = np.array([score(np.roll(held, int(k))) for k in shifts])
    return {
        "runs": len(random),
        "return_beats": float((random[:, 0] < ours[0]).mean()),
        "worst_fall_beats": float((random[:, 1] < ours[1]).mean()),
        "typical_random_fall": float(np.median(random[:, 1])),
    }


def drop_one(market: Market, cfg: dict, start: str, end: str) -> pd.DataFrame:
    """Switch each factor off once. Did the system need it?"""
    full = _run(market, cfg, start, end)
    base, rows = summary(full.equity, cfg), []
    for name, settings in cfg["factors"].items():
        if not settings["enabled"]:
            continue
        changed = copy.deepcopy(cfg)
        changed["factors"][name]["enabled"] = False
        without = _run(market, changed, start, end)
        s = summary(without.equity, cfg)
        low, high = _yearly_gap(full.equity, without.equity, cfg["evidence"]["seed"])
        verdict = "helped" if low > 0 else "hurt" if high < 0 else "can't tell"
        rows.append({"factor": name, "return_with": base["yearly_return"], "return_without": s["yearly_return"],
                     "fall_with": base["worst_fall"], "fall_without": s["worst_fall"], "gap_low": low, "gap_high": high, "verdict": verdict})
    return pd.DataFrame(rows)


def cost_stress(market: Market, cfg: dict, start: str, end: str) -> pd.DataFrame:
    rows = []
    for level in cfg["evidence"]["cost_levels"]:
        changed = copy.deepcopy(cfg)
        changed["costs"]["per_side"] = level
        s = summary(_run(market, changed, start, end).equity, cfg)
        rows.append({"cost_per_side": level, "yearly_return": s["yearly_return"], "worst_fall": s["worst_fall"]})
    return pd.DataFrame(rows)


def crash_grid(country_markets: dict[str, Market], cfg: dict) -> pd.DataFrame:
    """The same frozen rules, all five factors, in ten other countries and every crash since 2000."""
    changed = copy.deepcopy(cfg)
    changed["cash_rate"] = cfg["evidence"]["country_cash_rate"]
    rows = []
    for country, market in country_markets.items():
        result = _run(market, changed, None, None)
        rival = equal_exposure(market, result, changed)
        for crash, (start, end) in cfg["evidence"]["crashes"].items():
            ours, theirs = _window(result.equity, start, end), _window(rival, start, end)
            if ours is not None:
                rows.append({"country": country, "crash": crash, "rules": ours, "equal": theirs, "saved": ours - theirs})
    return pd.DataFrame(rows)


def deflated_sharpe(equity: pd.Series, trial_sharpes: list[float], cfg: dict) -> dict:
    """Adjust the Sharpe ratio for logged tries (Bailey, Lopez de Prado 2014). Planning versions are missing, so `chance_real` is too high."""
    r = equity.pct_change().dropna() - cfg["cash_rate"] / DAYS
    daily, n = r.mean() / r.std(), max(len(trial_sharpes), 1)
    normal, spread = NormalDist(), np.std(trial_sharpes, ddof=1) / math.sqrt(DAYS) if n > 1 else 0.0
    luck = spread * ((1 - np.euler_gamma) * normal.inv_cdf(1 - 1 / n) + np.euler_gamma * normal.inv_cdf(1 - 1 / (n * math.e))) if n > 1 else 0.0
    error = math.sqrt(1 - r.skew() * daily + (r.kurt() + 2) / 4 * daily**2)
    return {"trials": n, "sharpe": float(daily * math.sqrt(DAYS)), "sharpe_from_luck": float(luck * math.sqrt(DAYS)),
            "chance_real": float(normal.cdf((daily - luck) * math.sqrt(len(r) - 1) / error))}


def _run(market: Market, cfg: dict, start, end) -> Result:
    return run_backtest(market, compute_signals(market, cfg), cfg, start, end)


def _window(equity: pd.Series, start: str, end: str) -> float | None:
    part = equity.loc[start:end]
    if len(part) < 20 or equity.index[0] > pd.Timestamp(start):
        return None
    return part.iloc[-1] / part.iloc[0] - 1


def _yearly_gap(a: pd.Series, b: pd.Series, seed: int, block: int = 20, runs: int = 1000) -> tuple[float, float]:
    """95% range for the yearly return difference, resampling 20-day blocks."""
    gap = (a.pct_change() - b.pct_change()).dropna().to_numpy()
    rng, blocks = np.random.default_rng(seed), math.ceil(len(gap) / block)
    starts = rng.integers(0, len(gap), (runs, blocks))
    index = (starts[:, :, None] + np.arange(block)) % len(gap)
    means = gap[index].reshape(runs, -1).mean(axis=1) * DAYS
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))
