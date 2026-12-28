from datetime import datetime, timedelta

import pandas as pd
import pytest

seal = pytest.importorskip("btb.seal")
engine = pytest.importorskip("btb.engine")
factors = pytest.importorskip("btb.factors")


@pytest.fixture
def sealed(market, cfg):
    result = engine.run_backtest(market, factors.compute_signals(market, cfg), cfg)
    return seal.make_seal(market, result, cfg)


def test_a_fresh_seal_is_intact_and_complete(sealed):
    assert seal.is_intact(sealed)
    assert {"uses_prices_up_to", "decision", "reason", "order_for_next_close", "share_invested_now"} <= set(sealed)


def test_changing_the_decision_breaks_the_seal(sealed):
    assert not seal.is_intact(sealed | {"decision": "BUY" if sealed["decision"] != "BUY" else "SELL"})


def test_adding_the_outcome_keeps_the_seal_intact(sealed):
    done = seal.settle(sealed, "2019-01-01", sealed["last_close"] * 1.02)
    assert seal.is_intact(done)
    assert done["outcome"]["market_move"] == pytest.approx(0.02)


def test_the_settling_time_splits_sealing_from_settling(cfg):
    close = datetime.fromisoformat(cfg["seal"]["settles_at"])
    assert not seal.has_settled(cfg["seal"]["settles_at"], close - timedelta(seconds=1))
    assert seal.has_settled(cfg["seal"]["settles_at"], close)
    assert seal.has_settled(cfg["seal"]["settles_at"], close + timedelta(seconds=1))


def test_settling_uses_the_first_close_after_the_seal():
    closes = pd.Series([100.0, 101.0, 104.0], index=pd.to_datetime(["2001-02-23", "2001-02-26", "2001-03-01"]).tz_localize("Asia/Kolkata"))
    assert seal.first_close_after(closes, "2001-02-23") == ("2001-02-26", 101.0)
    assert seal.first_close_after(closes, "2001-03-01") is None


def test_a_broken_seal_cannot_be_settled(sealed):
    with pytest.raises(ValueError):
        seal.settle(sealed | {"net_votes": 99}, "2019-01-01", 100.0)
