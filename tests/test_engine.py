import dataclasses

import pandas as pd
import pytest

engine = pytest.importorskip("btb.engine")
factors = pytest.importorskip("btb.factors")


def simple(cfg, fee=0.0, interest=0.0):
    """Invest the full cap at once, so results can be worked out by hand."""
    cfg["costs"]["per_side"], cfg["cash_rate"] = fee, interest
    cfg["risk"] |= {"target_vol": 100.0, "vol_window": 2, "stop": 0.10, "max_loss_per_trade": 0.10, "max_total_loss": 0.90}
    return cfg


def test_decides_today_and_trades_at_the_next_close(scripted, cfg):
    market, signals = scripted([100, 101, 100, 102, 104, 106, 103], [0, 0, 2, 2, 0, 0, 0])
    trade = engine.run_backtest(market, signals, simple(cfg)).trades.iloc[0]
    days = market.close.index
    assert (trade.entry_date, trade.entry_price) == (days[3], 102)  # voted in on day 2
    assert (trade.exit_date, trade.exit_price) == (days[5], 106)    # voted out on day 4
    assert trade.exit_reason == "votes"


def test_profit_matches_a_hand_calculation_with_costs(scripted, cfg):
    market, signals = scripted([100, 101, 100, 100, 110, 110, 110], [0, 0, 2, 0, 0, 0, 0])
    result = engine.run_backtest(market, signals, simple(cfg, fee=0.01))
    units = int(1_000_000 // (100 * 1.01))                          # 9,900 units bought on day 3
    assert result.trades.units.iloc[0] == units
    assert result.trades.pnl.iloc[0] == pytest.approx(units * 110 * 0.99 - units * 100 * 1.01)
    assert result.equity.iloc[-1] == pytest.approx(1_000_000 + result.trades.pnl.iloc[0])


def test_the_stop_sells_at_the_next_close_and_then_cools_off(scripted, cfg):
    market, signals = scripted([100, 101, 100, 100, 89, 88, 90, 95, 99], [0, 0, 2, 2, 2, 2, 2, 2, 2])
    result = engine.run_backtest(market, signals, simple(cfg))
    trade = result.trades.iloc[0]
    assert (trade.exit_reason, trade.exit_price) == ("stop", 88)
    assert "stop" in result.decisions.reason.iloc[4]
    assert (result.decisions.action.iloc[5:] == "STAY OUT").all()    # no jumping straight back in


def test_the_total_loss_limit_closes_the_position(scripted, cfg):
    settings = simple(cfg)
    settings["risk"] |= {"stop": 0.50, "max_loss_per_trade": 0.50, "max_total_loss": 0.15}
    market, signals = scripted([100, 101, 100, 100, 90, 84, 83, 90], [0, 0, 2, 2, 2, 2, 2, 2])
    result = engine.run_backtest(market, signals, settings)
    assert result.trades.exit_reason.iloc[0] == "total loss limit"
    assert result.trades.exit_price.iloc[0] == 83


def test_position_size_respects_the_loss_limit(market, cfg):
    size = engine.position_size(market.close, cfg)
    assert size.max() <= cfg["risk"]["max_loss_per_trade"] / cfg["risk"]["stop"] + 1e-9
    assert size.min() >= 0


def test_idle_cash_earns_interest(scripted, cfg):
    market, signals = scripted([100.0] * 253, [0] * 253)
    result = engine.run_backtest(market, signals, simple(cfg, interest=0.05))
    assert result.equity.iloc[-1] / result.equity.iloc[0] == pytest.approx((1 + 0.05 / 252) ** 252)


def test_the_account_always_adds_up(market, cfg):
    result = engine.run_backtest(market, factors.compute_signals(market, cfg), cfg)
    assert result.equity.iloc[0] == cfg["capital"]
    assert result.weight.between(0, 1).all()                        # never borrows, never goes short
    assert result.decisions.index.equals(result.equity.index)
    assert result.decisions.reason.str.len().min() > 10


def test_a_shorter_history_gives_the_same_past(market, cfg):
    day = market.close.index[1800]
    cut = dataclasses.replace(market, close=market.close[:day], fear=market.fear[:day], world=market.world[:day], countries=market.countries[:day])
    full = engine.run_backtest(market, factors.compute_signals(market, cfg), cfg)
    early = engine.run_backtest(cut, factors.compute_signals(cut, cfg), cfg)
    pd.testing.assert_series_equal(full.equity[:day], early.equity)
