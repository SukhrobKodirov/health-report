"""Command-line entry point: python3 -m healthreport"""

import argparse
import socket
import sys
from pathlib import Path

from healthreport.report import format_alert, format_report
from healthreport.rules import evaluate_all, load_thresholds, result_key
from healthreport.runner import run_all
from healthreport.state import find_changes, load_state, save_state
from healthreport.telegram import TelegramError, send_message


def main() -> int:
    parser = argparse.ArgumentParser(prog="healthreport")
    parser.add_argument(
        "--checks-dir",
        type=Path,
        default=Path("checks"),
        help="folder with check scripts (default: ./checks)",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/health-report.toml.example"),
        help="thresholds file (TOML)",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=Path("state.json"),
        help="report: full status; alert: only changes since last run",
    )
    parser.add_argument(
        "--mode",
        choices=["report", "alert"],
        default="report",
        help="report: full status; alert: only changes since last run",
    )
    parser.add_argument(
        "--send", action="store_true", help="send the message to Telegram"
    )
    args = parser.parse_args()

    results, failures = run_all(args.checks_dir)
    thresholds = load_thresholds(args.config) if args.config.exists() else {}
    levels = evaluate_all(results, thresholds)
    hostname = socket.gethostname()

    if args.mode == "report":
        message = format_report(results, failures, hostname, levels)
    else:
        changes = find_changes(load_state(args.state), levels)
        if not changes:
            save_state(args.state, levels)
            print("no changes")
            return 1 if failures else 0
        values = {result_key(r.check, r.target): f"{r.value} {r.unit}" for r in results}
        message = format_alert(changes, values, hostname)

    print(message)
    if args.send:
        try:
            send_message(message)
        except TelegramError as exc:
            print(f"Telegram delivery failed: {exc}", file=sys.stderr)
            return 2
    if args.mode == "alert":
        save_state(args.state, levels)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
