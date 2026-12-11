"""Turn a check value into OK, WARNING or CRITICAL using the thresholds config."""

import tomllib
from enum import Enum
from pathlib import Path


class Level(Enum):
    OK = "OK"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

def load_thresholds(path: Path) -> dict:
    with path.open("rb") as f:
        return tomllib.load(f)["checks"]

def evaluate(value: float, rule: dict) -> Level:
    if rule["direction"] == "above":
        if value >= rule["critical"]:
            return Level.CRITICAL
        if value >= rule["warning"]:
            return Level.WARNING
    elif rule["direction"] == "below":
        if value <= rule["critical"]:
            return Level.CRITICAL
        if value <= rule["warning"]:
            return Level.WARNING
    else:
        raise ValueError(f"unknown direction: {rule['direction']!r}")
    return Level.OK

def result_key(check: str, target: str) -> str:
    return f"{check}:{target}"

def evaluate_all(results: list, thresholds: dict) -> dict[str, Level]:
    """return {"disk_used:/": Level.OK, ...} for every result that has a rule."""
    levels: dict[str, Level] = {}
    for r in results:
        rule = thresholds.get(r.check)
        if rule is None or r.value is None:
            continue
        levels[result_key(r.check, r.target)] = evaluate(r.value, rule)
    return levels

