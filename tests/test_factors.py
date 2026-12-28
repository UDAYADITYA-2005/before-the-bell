import dataclasses

import pandas as pd
import pytest

factors = pytest.importorskip("btb.factors")


def test_one_vote_per_enabled_factor_every_day(market, cfg):
    signals = factors.compute_signals(market, cfg)
    assert list(signals.votes.columns) == [n for n, s in cfg["factors"].items() if s["enabled"]]
    assert signals.votes.index.equals(market.close.index)
    assert set(signals.votes.to_numpy().ravel()) <= {-1, 0, 1}


def test_no_factor_can_see_the_future(market, cfg):
    """Cut the data off early. Every earlier vote must stay exactly the same."""
    day = market.close.index[1500]
    cut = dataclasses.replace(market, close=market.close[:day], fear=market.fear[:day], world=market.world[:day], countries=market.countries[:day])
    full, early = factors.compute_signals(market, cfg), factors.compute_signals(cut, cfg)
    pd.testing.assert_frame_equal(full.votes[:day], early.votes)


def test_the_us_close_of_the_same_day_is_not_used(market, cfg):
    """New York closes after Mumbai, so today's US price cannot affect today's vote."""
    day = market.close.index[-1]
    world, countries = market.world.copy(), market.countries.copy()
    world[day], countries.loc[day] = world[day] * 0.5, countries.loc[day] * 0.5
    changed = factors.compute_signals(dataclasses.replace(market, world=world, countries=countries), cfg)
    pd.testing.assert_series_equal(factors.compute_signals(market, cfg).votes.loc[day], changed.votes.loc[day])


def test_steady_rise_and_steady_fall(market, cfg):
    days = market.close.index
    up = pd.Series(range(100, 100 + len(days)), index=days, dtype=float)
    down = pd.Series(range(9000, 9000 - len(days), -1), index=days, dtype=float)
    for price, vote in ((up, 1), (down, -1)):
        table = pd.DataFrame({name: price for name in market.countries})
        votes = factors.compute_signals(dataclasses.replace(market, close=price, world=price, countries=table), cfg).votes.iloc[-1]
        assert votes[["trend", "momentum", "world", "contagion"]].tolist() == [vote] * 4


def test_a_jump_in_fear_votes_against(market, cfg):
    fear = market.fear.copy()
    fear.iloc[-1] = fear.max() * 3
    assert factors.compute_signals(dataclasses.replace(market, fear=fear), cfg).votes["fear"].iloc[-1] == -1


def test_too_little_history_is_neutral(market, cfg):
    assert (factors.compute_signals(market, cfg).votes.iloc[:50] == 0).all().all()


def test_a_factor_can_be_switched_off(market, cfg):
    cfg["factors"]["momentum"]["enabled"] = False
    assert "momentum" not in factors.compute_signals(market, cfg).votes
