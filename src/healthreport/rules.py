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
