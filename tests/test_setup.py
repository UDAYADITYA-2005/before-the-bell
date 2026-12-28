"""Always runs, even before anything is built. Catches a broken config early."""
import pandas as pd


def test_the_years_never_overlap(cfg):
    train, check, unseen = (cfg["splits"][k] for k in ("train", "check", "unseen"))
    assert pd.Timestamp(train[1]) < pd.Timestamp(check[0]) <= pd.Timestamp(check[1]) < pd.Timestamp(unseen[0])


def test_there_are_five_factors(cfg):
    assert len(cfg["factors"]) == 5


def test_no_crash_window_reaches_the_unseen_years(cfg):
    assert all(pd.Timestamp(end) < pd.Timestamp(cfg["splits"]["unseen"][0]) for _, end in cfg["evidence"]["crashes"].values())
