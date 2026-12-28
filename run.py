"""Before the Bell. One command line for everything.

python run.py fetch      download prices and check them
python run.py train      backtest the training years
python run.py check      backtest the check years
python run.py evidence   luck, factors, costs and other countries
python run.py final      open the unseen years (needs the git tag rules-frozen)
python run.py seal       publish the newest decision (also needs the tag)
python run.py settle     add what happened (or pass --close 271.50)
python run.py report     build results/report.html
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from btb import evidence, metrics
from btb.config import config_hash, load_config
from btb.data import fetch_all, load_countries, load_market, price_corrections, quality_report
from btb.engine import run_backtest
from btb.factors import compute_signals
from btb.seal import first_close_after, has_settled, make_seal, settle

RESULTS, SEALED = Path("results"), Path("sealed")
FROZEN = ["config.yaml", "btb/factors.py", "btb/decide.py", "btb/engine.py", "btb/data.py", "btb/metrics.py", "btb/evidence.py",
          "btb/contracts.py", "btb/config.py", "data/raw"]      # everything that can change a result


def fetch() -> None:
    cfg = load_config()
    fetch_all(cfg)
    _show("Data check", quality_report(cfg))


def backtest(split: str) -> None:
    cfg = load_config()
    market = load_market(cfg, unlock=split == "unseen")
    start, end = cfg["splits"][split]
    result = run_backtest(market, compute_signals(market, cfg), cfg, start, end)
    equal, hold = evidence.equal_exposure(market, result, cfg), evidence.hold_everything(market, result, cfg)
    out = {
        "split": split, "settings": config_hash(cfg), "prices_corrected": price_corrections(cfg, unlock=split == "unseen"),
        "rules": metrics.summary(result.equity, cfg), "equal": metrics.summary(equal, cfg), "hold": metrics.summary(hold, cfg),
        "insurance": evidence.insurance_price(market, result, cfg), "trades": metrics.trade_stats(result),
        "targets": metrics.against_targets(result, cfg), "events": result.events,
        "yearly": _by_label(result.equity, "YE", "%Y"), "monthly": _by_label(result.equity, "ME", "%Y-%m"),
    }
    _write_json(RESULTS / f"{split}.json", out)
    pd.DataFrame({"rules": result.equity, "equal": equal, "hold": hold, "weight": result.weight}).to_csv(RESULTS / f"{split}_equity.csv", index_label="date")
    result.trades.to_csv(RESULTS / f"{split}_trades.csv", index=False)
    result.decisions.to_csv(RESULTS / f"{split}_decisions.csv", index_label="date")
    if split != "unseen":
        _log_trial(split, out)
    _show(f"{split}: rules", out["rules"] | out["trades"])
    _show("price of the insurance", out["insurance"])
    _show("against targets", out["targets"])


def run_evidence() -> None:
    """Uses the training and check years only."""
    cfg = load_config()
    market, start, end = load_market(cfg), cfg["splits"]["train"][0], cfg["splits"]["check"][1]
    result = run_backtest(market, compute_signals(market, cfg), cfg, start, end)
    countries = load_countries(cfg)
    grid = evidence.crash_grid(countries, cfg)
    grid.to_csv(RESULTS / "crash_grid.csv", index=False)
    out = {
        "insurance": evidence.insurance_price(market, result, cfg), "luck": evidence.luck_test(market, result, cfg),
        "drop_one": evidence.drop_one(market, cfg, start, end).to_dict("records"),
        "costs": evidence.cost_stress(market, cfg, start, end).to_dict("records"),
        "country_falls": evidence.country_falls(countries, cfg).to_dict("records"),
        "crash_cells": len(grid), "crash_cells_saved": int((grid.saved > 0).sum()), "crash_average_saved": float(grid.saved.mean()),
    }
    _write_json(RESULTS / "evidence.json", out)
    _show("evidence", {k: v for k, v in out.items() if not isinstance(v, list)})
    print(pd.DataFrame(out["drop_one"]).round(3).to_string(index=False))
    print(pd.DataFrame(out["country_falls"]).round(3).to_string(index=False))
    print(grid.pivot(index="country", columns="crash", values="saved").round(3).to_string())


def require_frozen_rules() -> None:
    """Anything that reads the unseen years must pass this first."""
    if _git("rev-parse", "--verify", "rules-frozen").returncode:
        sys.exit("Stop: commit your rules, then run `git tag rules-frozen`. The unseen years open only after that.")
    if _git("diff", "--quiet", "rules-frozen", "--", *FROZEN).returncode:
        sys.exit("Stop: the rules or prices changed after the tag. Restore them, or say openly in the report that you changed them.")


def final() -> None:
    """The unseen years. Counts every opening."""
    require_frozen_rules()
    count = _log_opening("final")
    backtest("unseen")
    print(f"\nThe unseen years have now been opened {count} time(s).")


def _log_opening(command: str) -> int:
    """Write down each opening before it happens, so a crash can't hide one."""
    log = RESULTS / "unseen_log.json"
    openings = json.loads(log.read_text()) if log.exists() else []
    openings.append({"opened_at": _now(), "command": command, "commit": _git("rev-parse", "HEAD").stdout.strip()})
    _write_json(log, openings)
    return len(openings)


def seal() -> None:
    require_frozen_rules()
    cfg = load_config()
    _refuse_late_seal(cfg)
    _log_opening("seal")
    market = load_market(cfg, unlock=True)
    result = run_backtest(market, compute_signals(market, cfg), cfg, cfg["splits"]["train"][0], None)
    sealed = make_seal(market, result, cfg)
    path = SEALED / f"after_{sealed['uses_prices_up_to']}.json"
    if path.exists():
        sys.exit(f"Stop: {path} already exists. A seal is written once.")
    _refuse_late_seal(cfg)      # again, in case the close passed while this ran
    _write_json(path, sealed)
    _show(str(path), sealed)


def _refuse_late_seal(cfg: dict) -> None:
    settles_at = cfg["seal"]["settles_at"]
    if has_settled(settles_at, datetime.now(timezone.utc)):
        sys.exit(f"Stop: the close at {settles_at} has passed, so this would not be sealed in advance.")


def run_settle(close: float | None) -> None:
    path = max(SEALED.glob("after_*.json"))
    sealed = json.loads(path.read_text())
    if not has_settled(sealed["settles_at"], datetime.now(timezone.utc)):
        sys.exit(f"Stop: this seal settles at {sealed['settles_at']}. Try again after that.")
    day = sealed["settles_at"][:10]
    if close is None:
        import yfinance as yf

        history = yf.Ticker(sealed["product"]).history(start=sealed["uses_prices_up_to"], auto_adjust=True)["Close"].dropna()
        found = first_close_after(history, sealed["uses_prices_up_to"])
        if found is None or found[0] != day:
            sys.exit(f"Stop: Yahoo's first close after the seal is not from {day}. Try again later, or pass --close.")
        close = found[1]
    _write_json(path, settle(sealed, day, close))
    _show(str(path), json.loads(path.read_text())["outcome"])


def report() -> None:
    from btb.report import build_report

    print("Report written to", build_report(RESULTS))


def _by_label(equity: pd.Series, freq: str, label: str) -> dict:
    returns = metrics.by_period(equity, freq)
    return dict(zip(returns.index.strftime(label), returns.tolist()))


def _log_trial(split: str, out: dict) -> None:
    """Log each run, so tries can be counted. About a dozen versions tried in planning are not in this list."""
    path = RESULTS / "trials.csv"
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        row = csv.writer(f)
        if new:
            row.writerow(["time", "split", "settings", "sharpe", "yearly_return", "worst_fall"])
        row.writerow([_now(), split, out["settings"], out["rules"]["sharpe"], out["rules"]["yearly_return"], out["rules"]["worst_fall"]])


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, default=_plain), encoding="utf-8")


def _plain(x):
    return x.item() if isinstance(x, np.generic) else str(x.date()) if isinstance(x, pd.Timestamp) else str(x)


def _show(title: str, values: dict) -> None:
    print(f"\n== {title}")
    for key, value in values.items():
        print(f"  {key.replace('_', ' '):24} {value:.4f}" if isinstance(value, float) else f"  {key.replace('_', ' '):24} {value}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["fetch", "train", "check", "evidence", "final", "seal", "settle", "report"])
    parser.add_argument("--close", type=float, help="settle by hand with this closing price")
    args = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    {"fetch": fetch, "train": lambda: backtest("train"), "check": lambda: backtest("check"), "evidence": run_evidence, "final": final,
     "seal": seal, "settle": lambda: run_settle(args.close), "report": report}[args.command]()


if __name__ == "__main__":
    main()
