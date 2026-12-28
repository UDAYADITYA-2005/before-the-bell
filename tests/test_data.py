import pandas as pd
import pytest

data = pytest.importorskip("btb.data")


@pytest.fixture
def cached(tmp_path, monkeypatch, cfg):
    """A complete fake download, running past the end of the unseen years."""
    monkeypatch.setattr(data, "RAW", tmp_path)
    days = pd.bdate_range("2021-01-01", "2026-12-31")
    names = ["product", "index", "fear", "world", "country_fear"] + ["country_" + c.replace(" ", "_") for c in cfg["data"]["countries"]]
    for k, name in enumerate(names):
        pd.Series(range(100 + k, 100 + k + len(days)), index=days, name="value").rename_axis("date").to_csv(tmp_path / f"{name}.csv")
    return tmp_path


def test_the_unseen_years_stay_locked(cached, cfg):
    end = pd.Timestamp(cfg["splits"]["check"][1])
    locked = data.load_market(cfg)
    assert max(s.index[-1] for s in (locked.close, locked.fear, locked.world, locked.countries)) <= end
    assert all(m.close.index[-1] <= end for m in data.load_countries(cfg).values())


def test_unlocking_stops_at_the_last_agreed_day(cached, cfg):
    assert data.load_market(cfg, unlock=True).close.index[-1] <= pd.Timestamp(cfg["splits"]["unseen"][1])


@pytest.fixture
def fund_and_index():
    days = pd.bdate_range("2019-01-01", periods=60)
    index = pd.Series([12000 + 40 * (k % 7) for k in range(60)], index=days, dtype=float)
    return index / 92, index


def test_a_close_ten_times_too_small_is_rescaled(fund_and_index, cfg):
    fund, index = fund_and_index
    broken = fund.copy()
    broken.iloc[30:32] /= 10
    fixed, changes = data.repair_fund(broken, index, cfg)
    pd.testing.assert_series_equal(fixed, fund, check_names=False, check_freq=False)
    assert len(changes) == 2


def test_an_unexplained_close_is_dropped(fund_and_index, cfg):
    fund, index = fund_and_index
    broken = fund.copy()
    broken.iloc[30] *= 0.85
    fixed, changes = data.repair_fund(broken, index, cfg)
    assert len(fixed) == 59 and broken.index[30] not in fixed.index and len(changes) == 1


def test_a_real_crash_is_left_alone(fund_and_index, cfg):
    fund, index = fund_and_index
    fund.iloc[30:] *= 0.87
    index.iloc[30:] *= 0.87
    assert data.repair_fund(fund, index, cfg)[1] == []


def test_a_real_price_gap_in_a_panic_is_kept(fund_and_index, cfg):
    fund, index = fund_and_index
    fund.iloc[30] *= 1.07                                            # 18 March 2020 was 6.7% away
    assert data.repair_fund(fund, index, cfg)[1] == []


def test_the_repair_never_looks_ahead(fund_and_index, cfg):
    fund, index = fund_and_index
    fund.iloc[30] /= 10
    whole, _ = data.repair_fund(fund, index, cfg)
    early, _ = data.repair_fund(fund.iloc[:40], index.iloc[:40], cfg)
    pd.testing.assert_series_equal(whole.iloc[:40], early, check_freq=False)


def test_a_broken_download_stops_everything(fund_and_index, cfg):
    fund, index = fund_and_index
    fund.iloc[30:40] *= 0.5
    with pytest.raises(ValueError):
        data.repair_fund(fund, index, cfg)


def test_a_bad_price_is_reported_and_repaired(cached, cfg):
    path = cached / "product.csv"
    prices = pd.read_csv(path, index_col="date").astype(float)
    prices.iloc[300] *= 10
    prices.to_csv(path)
    report = data.quality_report(cfg)
    assert report["days_far_from_index"] == 0 and str(prices.index[300]) in report["prices_corrected"]
