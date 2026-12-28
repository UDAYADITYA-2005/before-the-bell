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


def test_a_bad_price_is_reported(cached, cfg):
    path = cached / "product.csv"
    prices = pd.read_csv(path, index_col="date")
    prices.iloc[300] *= 10
    prices.to_csv(path)
    assert data.quality_report(cfg)["days_far_from_index"] == 2      # one jump up, one back down
