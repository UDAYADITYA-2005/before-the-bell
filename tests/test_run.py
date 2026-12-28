"""The guards in run.py. Nothing here opens real prices or touches git."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import run

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def guarded(monkeypatch, tmp_path, cfg):
    monkeypatch.setattr(run, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(run, "SEALED", tmp_path / "sealed")
    monkeypatch.setattr(run, "_git", lambda *a: SimpleNamespace(returncode=0, stdout="abc123\n"))
    monkeypatch.setattr(run, "load_config", lambda: cfg)
    return cfg


def _opened(*args, **kwargs):
    raise RuntimeError("opened")


def test_the_freeze_covers_every_file_that_can_change_a_result(monkeypatch):
    seen = []
    monkeypatch.setattr(run, "_git", lambda *a: seen.append(a) or SimpleNamespace(returncode=int(a[0] == "diff")))
    with pytest.raises(SystemExit, match="changed after the tag"):
        run.require_frozen_rules()
    needed = {"config.yaml", "data/raw"} | {f"btb/{m}.py" for m in ("factors", "decide", "engine", "data", "metrics", "evidence", "contracts", "config")}
    assert needed <= set(seen[-1]) and all((ROOT / path).exists() for path in needed)


def test_a_late_seal_is_refused_before_anything_opens(guarded, monkeypatch):
    guarded["seal"]["settles_at"] = "2001-01-01T15:30:00+05:30"
    monkeypatch.setattr(run, "load_market", _opened)
    with pytest.raises(SystemExit, match="has passed"):
        run.seal()
    assert not (run.RESULTS / "unseen_log.json").exists()


def test_every_opening_is_logged_with_its_command(guarded, monkeypatch):
    guarded["seal"]["settles_at"] = "2999-01-01T15:30:00+05:30"
    monkeypatch.setattr(run, "load_market", _opened)
    for command in (run.final, run.seal):
        with pytest.raises(RuntimeError, match="opened"):
            command()
    assert [o["command"] for o in json.loads((run.RESULTS / "unseen_log.json").read_text())] == ["final", "seal"]


def test_settling_too_early_is_refused(guarded):
    run._write_json(run.SEALED / "after_2026-12-24.json", {"settles_at": "2999-01-01T15:30:00+05:30"})
    with pytest.raises(SystemExit, match="Try again after"):
        run.run_settle(100.0)
