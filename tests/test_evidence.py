import dataclasses

import pytest

evidence = pytest.importorskip("btb.evidence")
engine = pytest.importorskip("btb.engine")
factors = pytest.importorskip("btb.factors")


@pytest.fixture
def result(market, cfg):
    cfg["evidence"]["luck_runs"] = 200
    return engine.run_backtest(market, factors.compute_signals(market, cfg), cfg, "2009-01-01")


def test_the_fair_rival_never_changes_its_position(market, result, cfg):
    cfg["cash_rate"] = 0.0
    daily = evidence.equal_exposure(market, result, cfg).pct_change().dropna()
    moves = market.close.pct_change().reindex(daily.index)
    share = (daily / moves).dropna()
    assert share.std() == pytest.approx(0, abs=1e-6)
    assert share.iloc[0] == pytest.approx(result.weight.shift(1).fillna(0).mean())


def test_the_insurance_price_is_a_plain_difference(market, result, cfg):
    p = evidence.insurance_price(market, result, cfg)
    assert p["fall_avoided"] == pytest.approx(p["worst_fall_rules"] - p["worst_fall_equal"])
    assert 0 < p["average_invested"] < 1


def test_the_luck_test_repeats_exactly(market, result, cfg):
    first, second = evidence.luck_test(market, result, cfg), evidence.luck_test(market, result, cfg)
    assert first == second
    assert 0 <= first["worst_fall_beats"] <= 1


def test_every_factor_gets_a_verdict(market, cfg):
    table = evidence.drop_one(market, cfg, "2009-01-01", "2014-12-31")
    assert sorted(table.factor) == sorted(cfg["factors"])
    assert set(table.verdict) <= {"helped", "hurt", "can't tell"}


def test_higher_costs_never_help(market, cfg):
    returns = evidence.cost_stress(market, cfg, "2009-01-01", "2014-12-31").yearly_return
    assert returns.is_monotonic_decreasing


def test_the_crash_table_covers_only_crashes_we_have_data_for(market, cfg):
    grid = evidence.crash_grid({"Testland": dataclasses.replace(market)}, cfg)
    assert set(grid.crash) == {"2011", "2015-16", "2018"}            # the made-up data runs from 2008 to 2018
    assert (grid.saved - (grid.rules - grid.equal)).abs().max() < 1e-12


def test_country_falls_cover_the_whole_history(market, cfg):
    row = evidence.country_falls({"Testland": market}, cfg).iloc[0]
    changed = cfg | {"cash_rate": cfg["evidence"]["country_cash_rate"]}
    result = engine.run_backtest(market, factors.compute_signals(market, changed), changed)
    assert row.rules == pytest.approx((result.equity / result.equity.cummax() - 1).min())
    assert row.equal < 0
