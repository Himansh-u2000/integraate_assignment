"""Command line (on Windows also: py -m northwind ...):

  python -m northwind run               consolidate and write every output
  python -m northwind explain <figure>  show a figure down to its source rows
  python -m northwind verify            re-run and compare with the committed outputs

  The agent layer (optional; the commands above never use it):
  python -m northwind investigate [ISS-003 ...]  investigate open issues, write agent_runs/proposals.json
  python -m northwind approve [P-003 --by NAME]  list proposals, or turn one into a decision
  python -m northwind agent-check                a small, real test of each model and key

Exit codes: 0 = complete (explain: found; verify: MATCH), 1 = stopped by a gate
(see output/issues.json), or not found, or no match, or the agent could not
finish; 2 = a settings file is missing or wrong.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import audit, pipeline
from .agent.config import DEFAULT_AGENT_FILE, AgentConfigError, load_agent_config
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
    explain_command = commands.add_parser("explain", help="show a figure down to its postings, rates, rules and source rows")
    explain_command.add_argument("figure", help="a control figure (total_assets), an account (1100), a statement key or a posting id")
    explain_command.add_argument("--full", action="store_true", help="show each rule in full")
    verify_command = commands.add_parser("verify", help="run again into an empty folder and compare with the committed outputs")
    investigate_command = commands.add_parser("investigate", help="investigate open issues and write proposals for a human (agent layer)")
    investigate_command.add_argument("issues", nargs="*", help="issue ids (default: every issue in the agent's categories)")
    mode = investigate_command.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true", help="use only saved runs; never call a model")
    mode.add_argument("--fresh", action="store_true", help="ignore saved runs and call the models again")
    mode.add_argument("--dry-run", action="store_true", help="say what would happen; call no model and write nothing")
    approve_command = commands.add_parser("approve", help="list the proposals, or approve one into decisions.json")
    approve_command.add_argument("proposal", nargs="?", help="a proposal id like P-003 (omit to list them)")
    approve_command.add_argument("--by", help="the name of the person approving (required to approve)")
    approve_command.add_argument("--reason", help="your reason, written into the decision")
    approve_command.add_argument("--unsure-ok", action="store_true", help="approve although the independent investigations disagreed")
    check_command = commands.add_parser("agent-check", help="send a small test to each model in config/agent.toml")
    for command in (investigate_command, approve_command, check_command):
        command.add_argument("--agent-config", type=Path, default=DEFAULT_AGENT_FILE, help="agent settings (default: config/agent.toml)")
    for command in (explain_command, verify_command, investigate_command, approve_command, check_command):
        command.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS_FILE, help="settings file (default: config/settings.toml)")
        command.add_argument("--data-dir", type=Path, help="read the data files from this folder instead")
        command.add_argument("--output-dir", type=Path, help="the outputs to use (default: the settings' output folder)")
    args = parser.parse_args(argv)

    try:
        settings = load_settings(args.settings, data_dir=args.data_dir, output_dir=args.output_dir)
    except SettingsError as exc:
        print(f"Settings error: {exc}", file=sys.stderr)
        return 2

    if args.command == "explain":
        try:
            print(audit.explain(settings, args.figure, full=args.full))
        except audit.AuditError as exc:
            print(f"explain: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.command == "verify":
        ok, report = audit.verify(settings)
        print("\n".join(report))
        return 0 if ok else 1
    if args.command in ("investigate", "approve", "agent-check"):
        return _agent_command(args, settings)

    result = pipeline.run(settings)
    _print_summary(settings, result)
    return 0 if result.status == pipeline.COMPLETE else 1


def _agent_command(args: argparse.Namespace, settings: Settings) -> int:
    from .agent import approve, check, investigator
    from .agent.client import AgentError

    try:
        config = load_agent_config(args.agent_config)
    except AgentConfigError as exc:
        print(f"Agent settings error: {exc}", file=sys.stderr)
        return 2
    try:
        if args.command == "agent-check":
            ok, lines = check.check_models(config)
            print("\n".join(lines))
            return 0 if ok else 1
        if args.command == "approve":
            if args.proposal is None:
                print("\n".join(approve.list_proposals(config)))
                return 0
            print("\n".join(approve.approve(settings, config, args.proposal, args.by or "", args.reason, args.unsure_ok)))
            return 0
        if args.dry_run:
            print("\n".join(investigator.plan(settings, config)))
            return 0
        mode = investigator.REPLAY if args.replay else investigator.FRESH if args.fresh else investigator.AUTO
        print("Investigating (proposals only: nothing here changes a figure)")
        document, sources = investigator.investigate(settings, config, args.issues, mode, progress=lambda line: print(line, flush=True))
    except (AgentError, approve.ApproveError) as exc:
        print(f"{args.command}: {exc}", file=sys.stderr)
        return 1
    for proposal in document["proposals"]:
        print("  " + approve.describe(proposal) + f"  [{sources[proposal['id']]}]")
    for skipped in document["not_investigated"]:
        print(f"  -      {skipped['issue']}  not investigated: {skipped['reason']}")
    print(f"Written: {config.runs_dir.name}/{investigator.PROPOSALS_FILE}. Approve with: py -m northwind approve <id> --by <name>")
    return 0


def _print_summary(settings: Settings, result: pipeline.RunResult) -> None:
    passed = sum(1 for gate in result.gates if gate.result == "PASS")
    print(f"Northwind consolidation FY{settings.fy_end.year}: {result.status}")
    print(f"  gates passed: {passed} of {len(result.gates)}; issues recorded: {len(result.issues)}")
    partial = [gate for gate in result.gates if gate.not_checked]
    if partial:
        print(f"  {len(partial)} of the passed gates could not check everything (an input is null; see run_manifest.json):")
        for gate in partial:
            print(f"    {gate.name}: not checked: {', '.join(gate.not_checked)}")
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
