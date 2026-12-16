"""Command line:  python -m northwind run   (on Windows also: py -m northwind run)

Exit codes: 0 = complete, 1 = stopped by a gate (see output/issues.json),
2 = the settings file is missing or wrong.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import pipeline
from .model import Severity
from .settings import DEFAULT_SETTINGS_FILE, Settings, SettingsError, load_settings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="northwind",
        description="Northwind Group consolidation for FY2024, presented in GBP.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run_command = commands.add_parser("run", help="consolidate the group and write every output file")
    run_command.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS_FILE, help="settings file (default: config/settings.toml)")
    run_command.add_argument("--data-dir", type=Path, help="read the data files from this folder instead")
    run_command.add_argument("--output-dir", type=Path, help="write the outputs to this folder instead")
    args = parser.parse_args(argv)

    try:
        settings = load_settings(args.settings, data_dir=args.data_dir, output_dir=args.output_dir)
    except SettingsError as exc:
        print(f"Settings error: {exc}", file=sys.stderr)
        return 2

    result = pipeline.run(settings)
    _print_summary(settings, result)
    return 0 if result.status == pipeline.COMPLETE else 1


def _print_summary(settings: Settings, result: pipeline.RunResult) -> None:
    passed = sum(1 for gate in result.gates if gate.result == "PASS")
    print(f"Northwind consolidation FY{settings.fy_end.year}: {result.status}")
    print(f"  gates passed: {passed} of {len(result.gates)}; issues recorded: {len(result.issues)}")
    if result.stopped_at:
        print(f"  stopped at stage {result.stopped_at}:")
        for issue in result.issues:
            if issue.severity is Severity.STOP:
                print(f"    {issue.id}: {issue.message}")
        print("  No statements were written. See issues.json for details.")
    print(f"  output folder: {settings.output_dir}")
    for path in result.written:
        print(f"    {path.name}")


if __name__ == "__main__":
    sys.exit(main())
