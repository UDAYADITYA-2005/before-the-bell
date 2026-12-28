import pandas as pd
import pytest

from btb.contracts import Result

metrics = pytest.importorskip("btb.metrics")


def account(values, start="2020-01-01"):
    return pd.Series(values, index=pd.bdate_range(start, periods=len(values)), dtype=float)


def test_worst_fall_is_measured_from_the_highest_point(cfg):
    s = metrics.summary(account([100, 120, 90, 110]), cfg)
    assert s["worst_fall"] == pytest.approx(-0.25)
    assert s["total_return"] == pytest.approx(0.10)


def test_a_year_is_a_calendar_year(cfg):
    four_years = pd.Series([100, 146.41], index=pd.to_datetime(["2020-01-01", "2024-01-01"]))
    assert metrics.summary(four_years, cfg)["yearly_return"] == pytest.approx(0.10)


def test_periods_multiply_back_to_the_total():
    equity = account([100 + i * 0.1 for i in range(600)])
    for freq in ("ME", "YE"):
        assert (1 + metrics.by_period(equity, freq)).prod() == pytest.approx(equity.iloc[-1] / equity.iloc[0])


def test_results_are_compared_with_the_targets(cfg):
    equity = account([100.0] * 21 + [102.0] * 21)
    trades = pd.DataFrame({"pnl": [10.0, -5.0, 8.0], "return_on_account": [0.01, -0.05, 0.008]})
    result = Result(equity, equity * 0, pd.DataFrame(index=equity.index), trades)
    targets = metrics.against_targets(result, cfg)
    assert targets["months_hit"] == 1
    assert targets["trade_limit_held"] is False                     # a 5% loss against a 4% plan is reported, not hidden
    assert metrics.trade_stats(result)["win_rate"] == pytest.approx(2 / 3)


def test_no_trades_is_not_an_error(cfg):
    equity = account([100.0] * 30)
    empty = pd.DataFrame(columns=["pnl", "return_on_account"])
    assert metrics.trade_stats(Result(equity, equity * 0, pd.DataFrame(), empty))["trades"] == 0
