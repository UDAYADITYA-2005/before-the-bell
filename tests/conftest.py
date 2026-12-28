"""Made-up markets for the tests. No test here touches the network or real prices."""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from btb.contracts import Market, Signals  # noqa: E402


@pytest.fixture
def cfg():
    return copy.deepcopy(yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8")))


def walk(days, seed, drift=0.0004, noise=0.011, start=100.0):
    steps = np.random.default_rng(seed).normal(drift, noise, len(days))
    return pd.Series(start * np.exp(np.cumsum(steps)), index=days)


@pytest.fixture
def market():
    days = pd.bdate_range("2008-01-01", "2018-12-31").as_unit("ns")
    countries = pd.DataFrame({f"C{i}": walk(days, 10 + i, 0.0002) for i in range(10)})
    fear = 15 + 5 * walk(days, 3, 0.0, 0.02, 1.0)
    return Market(close=walk(days, 1), fear=fear, world=walk(days, 2), countries=countries)


@pytest.fixture
def scripted():
    """Build a market and hand-written net votes, so a trade can be checked by hand."""

    def build(prices, net_votes):
        days = pd.bdate_range("2020-01-01", periods=len(prices)).as_unit("ns")
        votes = pd.DataFrame({"trend": net_votes}, index=days)
        return Market(close=pd.Series(prices, index=days, dtype=float)), Signals(votes, votes * 0.1)

    return build
