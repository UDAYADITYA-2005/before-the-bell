"""Download, cache and check prices. Nothing else touches the network."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from btb.contracts import Market

RAW = Path("data/raw")
MANIFEST = Path("data/manifest.json")


def fetch_all(cfg: dict) -> dict:
    """Save one CSV per series, then a manifest with row counts, date ranges and fingerprints."""
    import yfinance as yf

    RAW.mkdir(parents=True, exist_ok=True)
    tickers = {"product": cfg["product"]["ticker"], "index": cfg["product"]["index"], "fear": cfg["data"]["fear"],
               "world": cfg["data"]["world"], "country_fear": cfg["evidence"]["country_fear"]}
    tickers |= {_country_file(name): ticker for name, ticker in cfg["data"]["countries"].items()}
    for name, ticker in tickers.items():
        start = cfg["data"]["start"] if name in ("product", "index", "fear") else cfg["data"]["countries_start"]
        history = yf.Ticker(ticker).history(start=start, auto_adjust=True)
        if history.empty:
            raise RuntimeError(f"No data came back for {ticker}. Check the connection and try again.")
        _save(name, _plain_days(history["Close"]))
    return _write_manifest(cfg)


def load_market(cfg: dict, unlock: bool = False) -> Market:
    """Read the cached files. The unseen years are cut off unless `unlock` is True."""
    last = cfg["splits"]["unseen" if unlock else "check"][1]
    return Market(*(_read(name).loc[:last] for name in ("product", "fear", "world")), _country_table(cfg).loc[:last])


def load_countries(cfg: dict) -> dict[str, Market]:
    """One market per country fund, for the crash test. Stops where the unseen years begin."""
    last, table = cfg["splits"]["check"][1], _country_table(cfg)
    fear, world = _read("country_fear").loc[:last], _read("world").loc[:last]
    return {name: Market(table[name].dropna().loc[:last], fear, world, table.loc[:last]) for name in table}


def _country_table(cfg: dict) -> pd.DataFrame:
    return pd.DataFrame({name: _read(_country_file(name)) for name in cfg["data"]["countries"]}).ffill(limit=5)


def _country_file(name: str) -> str:
    return "country_" + name.replace(" ", "_")


def quality_report(cfg: dict) -> dict:
    """Compare the fund with the index it copies. Big gaps mean a bad price, not a real move."""
    last = cfg["splits"]["check"][1]
    fund, index = _read("product").loc[:last], _read("index").loc[:last]
    both = pd.DataFrame({"fund": fund.pct_change(), "index": index.reindex(fund.index).pct_change()}).dropna()
    odd = (both.fund - both["index"]).abs()
    return {"days": len(fund), "first": str(fund.index[0].date()), "last": str(fund.index[-1].date()),
            "days_far_from_index": int((odd > 0.05).sum()), "worst_gap": float(odd.max()), "worst_gap_day": str(odd.idxmax().date()),
            "longest_break_days": int(fund.index.to_series().diff().dt.days.max())}


def _plain_days(series: pd.Series) -> pd.Series:
    """Exchange-local dates with no clock or time zone."""
    series = series.dropna()
    series.index = pd.DatetimeIndex(series.index).tz_localize(None).normalize().as_unit("ns")
    return series[~series.index.duplicated(keep="last")].sort_index()


def _save(name: str, series: pd.Series) -> None:
    series.rename("value").rename_axis("date").to_csv(RAW / f"{name}.csv", date_format="%Y-%m-%d")


def _read(name: str) -> pd.Series:
    frame = pd.read_csv(RAW / f"{name}.csv", parse_dates=["date"], index_col="date")
    frame.index = frame.index.as_unit("ns")
    return frame["value"]


def _write_manifest(cfg: dict) -> dict:
    files = {}
    for path in sorted(RAW.glob("*.csv")):
        s = _read(path.stem)
        files[path.stem] = {"rows": len(s), "first": str(s.index[0].date()), "last": str(s.index[-1].date()),
                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()[:16]}
    manifest = {"downloaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": files}
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
