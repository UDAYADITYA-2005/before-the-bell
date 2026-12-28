import pandas as pd
import pytest

decide = pytest.importorskip("btb.decide").decide
NAMES = ["trend", "momentum", "fear", "world", "contagion"]


@pytest.mark.parametrize("votes, in_market, action", [
    ([1, 1, 1, 0, -1], False, "BUY"),       # net +2
    ([1, 1, 0, 0, -1], False, "STAY OUT"),  # net +1 is not enough to enter
    ([1, 1, 0, 0, -1], True, "HOLD"),       # but it is enough to stay
    ([1, 0, 0, 0, -1], True, "SELL"),       # net 0
    ([-1, -1, -1, -1, -1], False, "STAY OUT"),
])
def test_votes_become_the_right_action(cfg, votes, in_market, action):
    got = decide(pd.Series(votes, NAMES), pd.Series(0.1, NAMES), in_market, cfg)
    assert (got.action, got.net_votes) == (action, sum(votes))


def test_the_reason_explains_every_factor(cfg):
    got = decide(pd.Series([1, 1, 1, 0, -1], NAMES), pd.Series([0.05, 0.1, 0.4, None, 0.7], NAMES), False, cfg)
    assert got.reason.startswith("BUY")
    assert all(name in got.reason for name in NAMES)
