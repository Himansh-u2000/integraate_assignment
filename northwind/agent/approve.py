"""py -m northwind approve: a human turns one checked proposal into a decision.

The only way a proposal reaches decisions/decisions.json. Before writing, it
checks again that the proposal still fits the current inputs (the issue's
fingerprint is unchanged) and re-runs the trial consolidation. The decision
records who approved it and when; the model's own words are not copied into
it, so no model text ever becomes an input to the engine.
"""

from __future__ import annotations

import json
from datetime import date

from ..settings import Settings
from .config import AgentConfig
from .investigator import PROPOSALS_FILE
from .validator import DECISION_ACTIONS, compare, issue_key, next_decision_id, read_decisions, run_engine


class ApproveError(Exception):
    pass


def load_proposals(config: AgentConfig) -> dict:
    path = config.runs_dir / PROPOSALS_FILE
    if not path.is_file():
        raise ApproveError(f"{path.name} not found; run `py -m northwind investigate` first")
    return json.loads(path.read_text(encoding="utf-8"))


def what(proposal: dict) -> str:
    params = proposal.get("params") or {}
    if proposal.get("action") == "map_account":
        return f"map {params['entity']} {params['local_account']} to group account {params['group_account']}"
    if proposal.get("action") in ("hold_journal", "post_journal"):
        return f"{proposal['action'].removesuffix('_journal')} journal {params['journal']}"
    return proposal.get("action") or "no action"


def describe(proposal: dict) -> str:
    return f"{proposal['id']}  {proposal['issue']}  {proposal['status']:<15} {what(proposal)}"


def list_proposals(config: AgentConfig) -> list[str]:
    document = load_proposals(config)
    lines = [describe(p) for p in document["proposals"]]
    lines += [f"-      {s['issue']}  not investigated: {s['reason']}" for s in document["not_investigated"]]
    lines.append("Approve one with: py -m northwind approve <id> --by <your name>")
    return lines


def approve(settings: Settings, config: AgentConfig, proposal_id: str, by: str, reason: str | None, unsure_ok: bool) -> list[str]:
    if not by.strip():
        raise ApproveError("--by must name the person approving")
    document = load_proposals(config)
    proposal = next((p for p in document["proposals"] if p["id"] == proposal_id), None)
    if proposal is None:
        raise ApproveError(f"there is no proposal {proposal_id}")
    if proposal["action"] not in DECISION_ACTIONS:
        raise ApproveError(f"{proposal_id} proposes {proposal['action']}: nothing to approve, the issue stays with a human")
    if proposal["status"] == "agent_unsure" and not unsure_ok:
        raise ApproveError(f"{proposal_id}: the independent investigations disagreed; read both in proposals.json, "
                           "then add --unsure-ok to approve this one anyway")
    if proposal["status"] == "not_finished":
        raise ApproveError(f"{proposal_id} is not finished: a model service could not answer. "
                           "Run py -m northwind investigate again")
    if proposal["status"] not in ("awaiting_human", "agent_unsure"):
        raise ApproveError(f"{proposal_id} has status {proposal['status']}")
    existing = [d.get("id") for d in read_decisions(settings)["decisions"] if d.get("proposal") == proposal_id]
    if existing:
        raise ApproveError(f"{proposal_id} is already approved as {', '.join(existing)}")

    # Still the same data, settings and code, and the same issue? Other decisions
    # may have been approved since: the trial run below checks this one with them.
    baseline = run_engine(settings)
    same_inputs = {k: v for k, v in baseline.inputs.items() if k != "decisions_file"} == \
                  {k: v for k, v in document["inputs"].items() if k != "decisions_file"}
    issue = next((i for i in baseline.issues if issue_key(i) == proposal["issue_key"]), None)
    if not same_inputs or issue is None:
        raise ApproveError(f"the data, settings or code changed since {proposal_id} was made, or its issue is gone; "
                           "run `py -m northwind investigate` again")
    decision = {"id": next_decision_id(settings), "action": proposal["action"], **proposal["params"],
                "reason": reason.strip() if reason and reason.strip() else f"Approved agent proposal {proposal_id} for {proposal['issue']}.",
                "approved_by": by.strip(), "approved_on": date.today().isoformat(), "proposal": proposal_id}
    problems, effect = compare(baseline, run_engine(settings, decision), issue)
    if problems:
        shown = [p if isinstance(p, str) else p.value for p in problems]
        raise ApproveError(f"{proposal_id} no longer passes the trial run: {'; '.join(shown)}")

    document = read_decisions(settings)
    document["decisions"].append(decision)
    settings.decisions_file.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    lines = [f"Added {decision['id']} to {settings.decisions_file.name}: {what(proposal)}.",
             f"Trial run: {effect['run']}, {effect['checks_passed']} checks passed; {proposal['issue']} {effect['issue_after']}."]
    for key, change in effect["control_figures_changed"].items():
        lines.append(f"  {key}: {change['from']} -> {change['to']}" + (f" ({change['change']})" if "change" in change else ""))
    lines.append("Run `py -m northwind run` to apply it to the outputs.")
    return lines
