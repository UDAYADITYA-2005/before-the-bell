"""Publish a decision before the price that settles it exists, and make it tamper-evident."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

from btb.config import config_hash
from btb.contracts import Market, Result


def make_seal(market: Market, result: Result, cfg: dict) -> dict:
    """The newest decision, the order it creates and what we already hold."""
    day, last = result.decisions.index[-1], result.decisions.iloc[-1]
    body = {
        "product": cfg["product"]["ticker"], "uses_prices_up_to": str(day.date()),
        "last_close": round(float(market.close.loc[day]), 4), "share_invested_now": round(float(result.weight.iloc[-1]), 4),
        "decision": last["action"], "net_votes": int(last["net_votes"]), "reason": last["reason"],
        "order_for_next_close": {"BUY": f"buy with {last['size']:.0%} of the account", "SELL": "sell everything"}.get(last["action"], "no order"),
        "settings": config_hash(cfg), "written_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    return body | {"sha256": fingerprint(body)}


def fingerprint(body: dict) -> str:
    text = json.dumps({k: v for k, v in body.items() if k not in ("sha256", "outcome")}, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def is_intact(seal: dict) -> bool:
    return seal.get("sha256") == fingerprint(seal)


def settle(seal: dict, next_day: str, next_close: float) -> dict:
    """Add what happened. The sealed part stays exactly as it was."""
    if not is_intact(seal):
        raise ValueError("This seal was changed after it was written.")
    move = next_close / seal["last_close"] - 1
    return seal | {"outcome": {"day": next_day, "close": next_close, "market_move": move, "effect_on_account": seal["share_invested_now"] * move}}
