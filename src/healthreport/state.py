"""Remember each check's last level between runs, and fin what changed."""

import json
from pathlib import Path

from healthreport.rules import Level


def load_state(path: Path) -> dict[str, str]:
    """Return the saved levels, or {} if there is no usable state file."""
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_state(path: Path, levels: dict[str, Level]) -> None:
    """Write levels atomically: a crash mid-write never leaves half a file."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({k: v.value for k, v in levels.items()}, indent=2))
    tmp.replace(path)


def find_changes(old: dict[str, str], new: dict[str, Level]) -> list[tuple[str, str, Level]]:
    """Return (key, old_level, new_level) for every check whose level changed."""
    changes = []
    for key, level in new.items():
        before = old.get(key, Level.OK.value)
        if before != level.value:
            changes.append((key, before, level))
    return changes