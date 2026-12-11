"""Turn results into human-readable text."""

from healthreport.rules import Level, result_key
from healthreport.runner import Failure, Result

ICONS = {Level.OK: "✅", Level.WARNING: "⚠️", Level.CRITICAL: "🔴"}
ORDER = [Level.OK, Level.WARNING, Level.CRITICAL]


def worst(levels: dict[str, Level]) -> Level:
    return max(levels.values(), key=ORDER.index, default=Level.OK)


def format_report(
    results: list[Result],
    failures: list[Failure],
    hostname: str,
    levels: dict[str, Level] | None = None,
) -> str:
    levels = levels or {}
    header = f"Health Report: {hostname}"
    if levels:
        header += f" {ICONS[worst(levels)]} {worst(levels).value}"
    lines = [header, ""]
    for r in results: 
        line = f"{r.check} ({r.target}): {r.value} {r.unit}"
        level = levels.get(result_key(r.check, r.target))
        if level is not None:
            line+= f" {ICONS[level]}"
        lines.append(line)
    if failures:
        lines.append("")
        lines.append("Failures:")
        for f in failures:
            lines.append(f"- {f.source}: {f.reason}")
    return "\n".join(lines)


def format_alert(changes: list[tuple[str, str, Level]], values: dict[str, str], hostname: str) -> str:
    lines = [f"Alert: {hostname}", ""]
    for key, before, after in changes:
        label = "RECOVERED" if after is Level.OK else after.value
        lines.append(f"{ICONS[after]} {label} {key} = {values.get(key, '?')} (was {before})")
    return "\n".join(lines)