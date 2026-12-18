"""Investigate open issues and write proposals for a human.

For each issue in the categories named in config/agent.toml:
  - the engine runs once in a temporary folder, for the current issues;
  - the investigator (a model with read-only tools) looks at the rows and
    proposes one action from a fixed menu; the checker tests it;
  - this happens independent_runs times, separately; if the answers differ,
    the proposal is marked agent_unsure;
  - every request and answer is saved in agent_runs/runs/, named by the
    issue's fingerprint (the issue, the inputs, the code and these settings).
    The same fingerprint later means the same investigation: it is replayed
    from the file with no model call. That is the cache, the replay and the
    privacy log in one.
The result is agent_runs/proposals.json. Nothing here changes a figure.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from .. import pipeline
from ..settings import REPO_ROOT, Settings
from . import prompts
from .client import AgentError, Budget, LiveTransport, ModelClient, ReplayMismatch, ReplayTransport, canonical
from .config import AgentConfig
from .guard import TextGuard
from .providers import Conversation
from .sources import Sources
from .tools import PROPOSE, Toolbox, check_args, issue_view, normalise, tool_specs
from .validator import Checker, EngineRun, Verdict, issue_key, run_engine

PROPOSALS_FILE = "proposals.json"
RUNS_FOLDER = "runs"
AUTO, REPLAY, FRESH, SAVED_ONLY = "auto", "replay", "fresh", "saved_only"
LIVE, SAVED = "asked the models", "replayed the saved run (no model call)"
PROPOSALS_NOTE = (
    "Written by `py -m northwind investigate`. A proposal changes nothing until a human approves it with "
    "`py -m northwind approve <id> --by <name>`; the next run then uses it. cause_by_model is the model's own "
    "words and is not checked. Everything else was checked by code: the evidence rows exist and were shown to "
    "the model, and effect_if_approved comes from a full trial run of the consolidation."
)


@dataclass
class Context:
    settings: Settings
    config: AgentConfig
    baseline: EngineRun
    sources: Sources
    checker: Checker
    specs: tuple[dict, ...]
    issues: dict[str, dict]


def build_context(settings: Settings, config: AgentConfig) -> Context:
    baseline = run_engine(settings)
    if baseline.status != pipeline.COMPLETE:
        raise AgentError("the consolidation stops on its own (see py -m northwind run); fix that before investigating")
    sources = Sources(settings, config, baseline.journal_status())
    return Context(settings, config, baseline, sources, Checker(settings, sources, baseline),
                   tool_specs(sources, config), {i["id"]: i for i in baseline.issues})


def issue_fingerprint(inputs: dict, config: AgentConfig, issue: dict) -> str:
    """Names the saved run of one issue.

    It changes when the issue, the data, the decisions, the settings or the agent
    settings change. The code is left out on purpose: a replay runs the current
    code and must send every request exactly as saved (ReplayTransport), so a
    code change that matters to the agent is caught there, and one that does
    not (a report format, say) does not throw away a paid-for investigation.
    """
    document = {"issue": issue, "inputs": {k: v for k, v in inputs.items() if k != "code"},
                "agent_settings": config.fingerprint}
    return hashlib.sha256(canonical(document).encode("utf-8")).hexdigest()


@dataclass
class Investigation:
    """One independent investigation of one issue."""

    outcome: str = "escalated"  # "proposal" or "escalated"
    action: str | None = None
    params: dict = field(default_factory=dict)
    proposal: dict | None = None
    effect: dict | None = None
    reason: str = ""
    tries: int = 0
    calls: int = 0
    tokens: int = 0
    reader_calls: int = 0
    models: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    withheld: int = 0
    exchanges: list = field(default_factory=list)
    # True when every model service failed (no credit, network, outage). Such a
    # run is not the agent's answer: it is saved, but investigated again later.
    outage: bool = False

    def key(self) -> tuple:
        return (self.outcome, self.action, tuple(sorted(self.params.items())))

    def summary(self) -> dict:
        return {"outcome": self.outcome, "action": self.action, "params": self.params, "reason": self.reason,
                "proposals_sent_back": self.tries, "model_calls": self.calls, "reader_calls": self.reader_calls,
                "tokens": self.tokens,
                "models_used": self.models, "texts_withheld": self.withheld, "notes": self.notes,
                "cut_short_by_service_failure": self.outage}


def investigate_once(ctx: Context, issue: dict, transport) -> Investigation:
    config = ctx.config
    budget = Budget(config)
    client = ModelClient(config, transport, budget)
    guard = TextGuard(ctx.settings, config, client)
    toolbox = Toolbox(ctx.sources, guard, config, ctx.issues, ctx.specs)
    conv = Conversation(prompts.INVESTIGATOR)
    result = Investigation()
    try:
        _loop(ctx, issue, client, guard, toolbox, conv, result)
    except ReplayMismatch:
        raise
    except AgentError as exc:  # the budget, or no model could answer
        result.outcome, result.reason = "escalated", str(exc)
    result.outage = client.out_of_models
    result.calls, result.reader_calls, result.tokens = budget.calls, budget.reader_calls, budget.tokens
    result.models, result.notes, result.withheld = client.used, client.notes, guard.withheld
    result.exchanges = client.exchanges
    return result


def _loop(ctx: Context, issue: dict, client: ModelClient, guard: TextGuard, toolbox: Toolbox,
          conv: Conversation, result: Investigation) -> None:
    view = json.dumps(guard.render(issue_view(issue)), ensure_ascii=False, indent=1)
    conv.add_user(prompts.FIRST_MESSAGE.format(issue=view, files=", ".join(ctx.sources.csv_files)))
    nudged = False
    last: list = []
    while True:
        turn = client.complete(conv, ctx.specs, purpose="investigator")
        conv.add_turn(turn)
        if turn.stop == "max_tokens":
            result.reason = "the model's answer was cut off at max_output_tokens"
            return
        if not turn.tool_calls:
            if nudged:
                result.reason = "the model stopped twice without a proposal"
                return
            nudged = True
            conv.add_user(prompts.NUDGE)
            continue
        answers, accepted = [], None
        for call in turn.tool_calls:
            if call.name != "propose":
                content, is_error = toolbox.run(call)
            elif accepted is not None:
                content, is_error = {"error": "a proposal was already accepted in this turn"}, True
            else:
                verdict = _check_proposal(ctx, issue, call.args, toolbox.seen)
                if verdict.ok:
                    accepted = verdict
                    content, is_error = {"accepted": True, "next": "The checker passed it. A human will decide."}, False
                else:
                    result.tries += 1
                    last = verdict.reasons
                    content, is_error = {"accepted": False, "reasons": guard.render(verdict.reasons)}, True
            answers.append({"id": call.id, "name": call.name, "content": content, "is_error": is_error})
        conv.add_results(answers)
        if accepted is not None:
            proposal = accepted.proposal
            result.action, result.params, result.proposal, result.effect = proposal["action"], proposal["params"], proposal, accepted.effect
            if proposal["action"] == "escalate_to_human":
                result.outcome, result.reason = "escalated", "the model escalated it"
            else:
                result.outcome = "proposal"
            return
        if result.tries >= ctx.config.max_tries:
            shown = [r if isinstance(r, str) else "(a message from the run)" for r in last]
            result.reason = f"the checker sent back {result.tries} proposals; the last reasons: {'; '.join(shown)}"
            return


def _check_proposal(ctx: Context, issue: dict, args: dict | None, seen: set) -> Verdict:
    if args is None:
        return Verdict(False, ["the arguments were not a JSON object"])
    args = normalise(args)
    problem = check_args(PROPOSE["parameters"], args)
    if problem:
        return Verdict(False, [problem])
    return ctx.checker.check(args, issue, seen)


# --- one issue: replay the saved run, or investigate ---------------------------------


def investigate_issue(ctx: Context, issue: dict, mode: str, progress=None) -> dict:
    config = ctx.config
    fingerprint = issue_fingerprint(ctx.baseline.inputs, config, issue)
    path = config.runs_dir / RUNS_FOLDER / f"{issue['id']}-{fingerprint[:12]}.json"
    note = None
    saved = json.loads(path.read_text(encoding="utf-8")) if mode != FRESH and path.is_file() else None
    if saved is not None and mode == AUTO and saved.get("finished") is False:
        # A service failure is not an answer: ask again. --replay still replays it.
        note = "the saved run was cut short because no model service could answer, so it was investigated again"
    elif saved is not None:
        try:
            runs = [_replay(ctx, issue, run["exchanges"]) for run in saved["runs"]]
            return _entry(issue, runs, fingerprint, path, SAVED, None)
        except ReplayMismatch as exc:
            if mode in (REPLAY, SAVED_ONLY):
                return _not_investigated(issue, f"the saved run no longer matches ({exc}); investigate it again")
            note = f"the saved run no longer matched ({exc}), so it was investigated again"
    if mode in (REPLAY, SAVED_ONLY):
        return _not_investigated(issue, "no saved run for the current inputs")
    runs = []
    for n in range(config.independent_runs):
        if progress:
            progress(f"    independent run {n + 1} of {config.independent_runs}")
        runs.append(investigate_once(ctx, issue, LiveTransport(progress)))
    path.parent.mkdir(parents=True, exist_ok=True)
    document = {"version": 1, "issue": issue["id"], "category": issue["category"], "issue_fingerprint": fingerprint,
                "note": "Every request sent to a model service and its answer, exactly. No API key is in here.",
                # false: a model service failed; a plain investigate asks again, --replay replays this.
                "finished": not any(run.outage for run in runs),
                "runs": [{"result": run.summary(), "exchanges": run.exchanges} for run in runs]}
    path.write_text(json.dumps(document, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return _entry(issue, runs, fingerprint, path, LIVE, note)


def _replay(ctx: Context, issue: dict, exchanges: list) -> Investigation:
    transport = ReplayTransport(exchanges)
    run = investigate_once(ctx, issue, transport)
    if not transport.finished():
        raise ReplayMismatch("the saved run has requests the program did not make")
    return run


def _entry(issue: dict, runs: list[Investigation], fingerprint: str, path: Path, source: str, note: str | None) -> dict:
    first = runs[0]
    if any(run.outage for run in runs):
        status = "not_finished"  # a service failed: no answer to approve, and no disagreement either
    elif any(run.key() != first.key() for run in runs):
        status = "agent_unsure"
    elif first.outcome == "escalated":
        status = "escalated"
    elif first.action == "keep_flag":
        status = "keep_flag"
    else:
        status = "awaiting_human"
    chosen = next((run for run in runs if run.outcome == "proposal"), first)
    proposal = chosen.proposal or {}
    entry = {
        "id": "P-" + issue["id"].removeprefix("ISS-"),
        "issue": issue["id"],
        "category": issue["category"],
        "status": status,
        "action": chosen.action,
        "params": chosen.params,
        "cause_by_model": proposal.get("cause", chosen.reason),
        "evidence": proposal.get("evidence", []),
        "confidence": proposal.get("confidence"),
        "effect_if_approved": chosen.effect,
        "independent_runs": [run.summary() for run in runs],
        "issue_fingerprint": fingerprint,
        "issue_key": issue_key(issue),
        "saved_run": path.relative_to(REPO_ROOT).as_posix() if path.is_relative_to(REPO_ROOT) else str(path),
    }
    if note:
        entry["note"] = note
    return {**entry, "_source": source}


def _not_investigated(issue: dict, reason: str) -> dict:
    return {"issue": issue["id"], "category": issue["category"], "reason": reason}


# --- the command -----------------------------------------------------------------------


def investigate(settings: Settings, config: AgentConfig, selected: list[str], mode: str, progress=print) -> dict:
    ctx = build_context(settings, config)
    eligible = [i for i in ctx.baseline.issues if i["category"] in config.categories]
    unknown = [s for s in selected if s not in {i["id"] for i in eligible}]
    if unknown:
        raise AgentError(f"not an issue the agent works on: {', '.join(unknown)} "
                         f"(categories: {', '.join(config.categories)})")
    proposals, skipped = [], []
    for issue in eligible:
        issue_mode = mode if not selected or issue["id"] in selected else SAVED_ONLY
        progress(f"  {issue['id']} {issue['category']}: " + ("investigating..." if issue_mode in (AUTO, FRESH) else "checking saved run..."))
        entry = investigate_issue(ctx, issue, issue_mode, progress)
        (proposals if "id" in entry else skipped).append(entry)
    sources = {p["id"]: p.pop("_source") for p in proposals}
    document = {"version": 1, "note": PROPOSALS_NOTE, "inputs": ctx.baseline.inputs,
                "proposals": proposals, "not_investigated": skipped}
    runs_dir = config.runs_dir
    runs_dir.mkdir(parents=True, exist_ok=True)
    (runs_dir / PROPOSALS_FILE).write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    _remove_stale_runs(config, proposals)
    return document, sources


def _remove_stale_runs(config: AgentConfig, proposals: list[dict]) -> None:
    """Saved runs for inputs that no longer exist would never be replayed again."""
    keep = {Path(p["saved_run"]).name for p in proposals}
    folder = config.runs_dir / RUNS_FOLDER
    if folder.is_dir():
        for path in folder.glob("ISS-*.json"):
            if path.name not in keep:
                path.unlink()


def plan(settings: Settings, config: AgentConfig) -> list[str]:
    """--dry-run: what investigate would do, with no model call."""
    from .providers import api_key

    ctx = build_context(settings, config)
    lines = ["Models, in order:"]
    for choice in config.models:
        lines.append(f"  {choice.label}: key {choice.api_key_env} " + ("found" if api_key(choice.api_key_env) else "NOT SET"))
    lines.append("Issues:")
    for issue in ctx.baseline.issues:
        if issue["category"] not in config.categories:
            continue
        fingerprint = issue_fingerprint(ctx.baseline.inputs, config, issue)
        path = config.runs_dir / RUNS_FOLDER / f"{issue['id']}-{fingerprint[:12]}.json"
        if path.is_file() and json.loads(path.read_text(encoding="utf-8")).get("finished") is not False:
            what = "saved run found, would replay with no model call"
        elif path.is_file():
            what = f"saved run was cut short by a service failure; would call a model again ({config.independent_runs} independent runs)"
        else:
            what = f"would call a model ({config.independent_runs} independent runs)"
        lines.append(f"  {issue['id']} {issue['category']}: {what}")
    skipped = sorted({i["category"] for i in ctx.baseline.issues} - set(config.categories))
    lines.append(f"Left to code, not investigated: {', '.join(skipped)}")
    return lines
