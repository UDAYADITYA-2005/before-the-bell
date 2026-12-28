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


def test_a_broken_seal_cannot_be_settled(sealed):
    with pytest.raises(ValueError):
        seal.settle(sealed | {"net_votes": 99}, "2019-01-01", 100.0)
