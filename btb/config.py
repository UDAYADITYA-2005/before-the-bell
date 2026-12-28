"""Load config.yaml and give it a fingerprint."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml


def load_config(path: str | Path = "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if sum(f["enabled"] for f in cfg["factors"].values()) == 0:
        raise ValueError("config.yaml: at least one factor must be enabled")
    if not 0 < cfg["risk"]["stop"] < 1:
        raise ValueError("config.yaml: risk.stop must be between 0 and 1")
    return cfg


def config_hash(cfg: dict) -> str:
    """Same settings, same fingerprint. Used in the trial log and the seal."""
    text = json.dumps(cfg, sort_keys=True, default=str)
    return hashlib.sha256(text.encode()).hexdigest()[:16]
