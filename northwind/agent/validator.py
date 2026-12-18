"""The checker: code that tests every proposal before a human sees it.

1. Format: the action is on the menu and has exactly its fields.
2. Fit: the action suits the issue's category, and it changes the account or
   journal the issue is about (not some other one).
3. Evidence: every cited row exists, was shown to the agent in this
   investigation, and at least one is behind the issue or names what changes.
4. Effect: the proposal is applied to a throwaway copy of the decisions and the
   whole consolidation runs again in a temporary folder. It fails if the run
   would stop, if any gate that passed would fail, or if the issue would stay
   exactly as it is. The changes to the control figures are worked out by code
   here, for the human to read before approving.
A failed check goes back to the agent with its reasons (max_tries times).
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import tempfile
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from .. import pipeline
from ..settings import Settings
from .sources import CHART_FILE, Sources, Text

DECISION_ACTIONS = ("map_account", "hold_journal", "post_journal")
NOTE_ACTIONS = ("keep_flag", "escalate_to_human")
FIELDS = {
    "map_account": ("entity", "local_account", "group_account"),
    "hold_journal": ("journal",),
    "post_journal": ("journal",),
    "keep_flag": (),
    "escalate_to_human": (),
}
SUBJECT_FIELDS = ("entity", "local_account", "group_account", "journal")
FITS = {
    "mapping_corrected": {"map_account", *NOTE_ACTIONS},
    "journal_held": {"map_account", "post_journal", "hold_journal", *NOTE_ACTIONS},
    "possible_repeat_journal": {"hold_journal", "post_journal", *NOTE_ACTIONS},
}
MAX_CAUSE = 1000
_REF = re.compile(r"([A-Za-z0-9_.-]+):L([0-9]+)")
_DECISION_ID = re.compile(r"D-([0-9]{3})")


@dataclass(frozen=True)
class EngineRun:
    status: str
    issues: tuple[dict, ...]
    gates: tuple[dict, ...]
    figures: dict | None
    inputs: dict  # the manifest's fingerprints of data, decisions, settings and code

    def journal_status(self) -> dict[str, str]:
        basis = (self.figures or {}).get("basis", {}).get("journals", {})
        names = {"posted": "posted", "rejected": "rejected", "held_for_review": "held"}
        return {journal: names[group] for group, ids in basis.items() if group in names for journal in ids}


def run_engine(settings: Settings, extra_decision: dict | None = None) -> EngineRun:
    """The whole consolidation, in a temporary folder; output/ is never touched."""
    with tempfile.TemporaryDirectory(prefix="northwind-check-") as folder:
        folder = Path(folder)
        decisions_file = settings.decisions_file
        if extra_decision is not None:
            document = read_decisions(settings)
            document["decisions"].append(extra_decision)
            decisions_file = folder / "decisions.json"
            decisions_file.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        out = folder / "out"
        result = pipeline.run(dataclasses.replace(settings, output_dir=out, decisions_file=decisions_file))
        issues = _read(out / pipeline.ISSUES_FILE)["issues"]
        manifest = _read(out / pipeline.MANIFEST_FILE)
        figures_path = out / settings.control_figures_file
        figures = _read(figures_path) if figures_path.is_file() else None
    return EngineRun(result.status, tuple(issues), tuple(manifest["gates"]), figures, manifest["inputs"])


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"), parse_float=str)  # amounts stay exact text


def read_decisions(settings: Settings) -> dict:
    return json.loads(settings.decisions_file.read_text(encoding="utf-8"))


def next_decision_id(settings: Settings) -> str:
    numbers = [int(m.group(1)) for d in read_decisions(settings)["decisions"]
               if isinstance(d, dict) and (m := _DECISION_ID.fullmatch(str(d.get("id", ""))))]
    return f"D-{max(numbers, default=0) + 1:03d}"


def issue_rows(issue: dict) -> set[tuple[str, int]]:
    rows = {(issue["file"], issue["line"])} if issue.get("file") and issue.get("line") else set()
    for ref in issue.get("refs") or []:
        match = _REF.match(ref)
        if match:
            rows.add((match.group(1), int(match.group(2))))
    return rows


def issue_names(issue: dict, token: str) -> bool:
    """Does the issue itself name this account or journal?"""
    text = " ".join([issue.get("message") or "", *(issue.get("refs") or [])])
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(token)}(?![A-Za-z0-9-])", text) is not None


def compare(baseline: EngineRun, trial: EngineRun, issue: dict) -> tuple[list, dict]:
    """Reasons the trial is worse (empty if none), and what it changes."""
    problems: list = []
    if trial.status != pipeline.COMPLETE:
        stops = [i for i in trial.issues if i["severity"] == "STOP"]
        problems.append("the run would stop, so no statements could be written:")
        problems.extend(Text(f"{i['category']}: {i['message']}", capped=False, reader=False) for i in stops)
    before = {(g["stage"], g["gate"]): g["result"] for g in baseline.gates}
    after = {(g["stage"], g["gate"]): g["result"] for g in trial.gates}
    worse = [gate for (stage, gate), result in before.items() if result == "PASS" and after.get((stage, gate)) != "PASS"]
    if worse:
        problems.append(f"these checks would fail: {', '.join(worse)}")
    # A person may overrule the engine's account rules (the engine keeps the decision and flags it);
    # the agent may not propose that. The rules are the engine's own, so there is one set, not two.
    rule_flags = ("decision_breaks_keyword_rule", "cash_account_mapped_outside_cash")
    known_breaks = {_key(i) for i in baseline.issues if i["category"] in rule_flags}
    breaks = [i for i in trial.issues if i["category"] in rule_flags and _key(i) not in known_breaks]
    if breaks:
        problems.append("the mapping goes against the engine's own account rules, which only a person may overrule:")
        problems.extend(Text(i["message"], capped=False, reader=False) for i in breaks)
    same = _key(issue)
    if any(_key(i) == same for i in trial.issues):
        problems.append(f"{issue['id']} would stay exactly as it is, so the proposal changes nothing about it")
    known = {_place(i) for i in baseline.issues}
    passed = sum(1 for g in trial.gates if g["result"] == "PASS")
    effect = {
        "run": trial.status,
        "checks_passed": f"{passed} of {len(trial.gates)}",
        "issue_after": "gone" if not any(_place(i) == _place(issue) for i in trial.issues) else "changed",
        "new_issues": [{"category": i["category"], "message": i["message"]} for i in trial.issues if _place(i) not in known],
        "control_figures_changed": figure_changes(baseline.figures or {}, trial.figures or {}),
    }
    return problems, effect


def _key(issue: dict) -> tuple:
    return (issue["category"], issue["action"], issue["message"], tuple(issue["refs"]))


def issue_key(issue: dict) -> str:
    """The issue without its number: numbers shift when another issue goes away."""
    return hashlib.sha256(json.dumps(_key(issue), ensure_ascii=False).encode("utf-8")).hexdigest()


def _place(issue: dict) -> tuple:
    return (issue["category"], issue["file"], issue["line"], tuple(issue["refs"]))


def figure_changes(before: dict, after: dict) -> dict:
    changes = {}
    for key in before:
        if key in ("null_reasons", "basis"):
            continue
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        entry = {"from": old, "to": new}
        if isinstance(old, (str, int)) and isinstance(new, (str, int)):
            entry["change"] = str(Decimal(new) - Decimal(old))
        changes[key] = entry
    return changes


@dataclass(frozen=True)
class Verdict:
    ok: bool
    reasons: list
    proposal: dict | None = None
    effect: dict | None = None


class Checker:
    def __init__(self, settings: Settings, sources: Sources, baseline: EngineRun) -> None:
        self.settings = settings
        self.sources = sources
        self.baseline = baseline
        self.entities = {row["entity_id"] for row in sources.rows("entities.csv").values()}
        self.chart = {row["account_code"] for row in sources.rows(CHART_FILE).values()}

    def check(self, args: dict, issue: dict, seen: set[tuple[str, int]]) -> Verdict:
        reasons = self._format(args)
        if reasons:
            return Verdict(False, reasons)
        action = args["action"]
        params = {key: args[key].strip() for key in FIELDS[action]}
        evidence = [(e["file"], e["line"]) for e in args["evidence"]]
        reasons = self._fit(action, params, issue) + self._evidence(action, params, evidence, issue, seen)
        if reasons:
            return Verdict(False, reasons)
        proposal = {"action": action, "params": params, "cause": args["cause"].strip(),
                    "evidence": [f"{file}:L{line}" for file, line in evidence], "confidence": args["confidence"]}
        if action not in DECISION_ACTIONS:
            return Verdict(True, [], proposal)
        decision = {"id": next_decision_id(self.settings), "action": action, **params,
                    "reason": "Trial run of an agent proposal; not approved.", "approved_by": "checker (not a person)"}
        problems, effect = compare(self.baseline, run_engine(self.settings, decision), issue)
        if problems:
            return Verdict(False, problems)
        return Verdict(True, [], proposal, effect)

    def _format(self, args: dict) -> list[str]:
        action = args.get("action")
        if action not in FIELDS:
            return [f"action must be one of {', '.join(FIELDS)}"]
        reasons = []
        for key in SUBJECT_FIELDS:
            wanted = key in FIELDS[action]
            value = args.get(key)
            if wanted and (not isinstance(value, str) or not value.strip()):
                reasons.append(f'{action} needs the field "{key}" filled in (it was {"missing" if value is None else "empty"})')
            elif not wanted and value not in (None, ""):
                reasons.append(f'{action} does not use "{key}"; give it as an empty string')
        cause = args.get("cause")
        if not isinstance(cause, str) or not cause.strip() or len(cause) > MAX_CAUSE:
            reasons.append(f"cause must be text of 1 to {MAX_CAUSE} characters")
        if action != "escalate_to_human" and not args.get("evidence"):
            reasons.append(f"{action} needs at least one evidence row")
        return reasons

    def _fit(self, action: str, params: dict, issue: dict) -> list[str]:
        allowed = FITS.get(issue["category"], set(NOTE_ACTIONS))
        if action not in allowed:
            return [f"{action} does not fit a {issue['category']} issue; choose from {', '.join(sorted(allowed))}"]
        reasons = []
        if action == "map_account":
            if params["entity"] not in self.entities:
                reasons.append(f"entity must be one of {', '.join(sorted(self.entities))}")
            elif params["local_account"] not in self.sources.entity_accounts(params["entity"]):
                reasons.append(f"{params['entity']} has no local account {params['local_account']}")
            if params["group_account"] not in self.chart:
                reasons.append(f"group account {params['group_account']} is not in {CHART_FILE}")
            if not issue_names(issue, params["local_account"]):
                reasons.append(f"{issue['id']} is not about {params['local_account']}")
        elif action in ("hold_journal", "post_journal"):
            if params["journal"] not in self.sources.journals:
                reasons.append(f"there is no journal {params['journal']}")
            elif not issue_names(issue, params["journal"]):
                reasons.append(f"{issue['id']} is not about {params['journal']}")
        return reasons

    def _evidence(self, action: str, params: dict, evidence: list, issue: dict, seen: set) -> list[str]:
        reasons = []
        for file, line in evidence:
            if not self.sources.exists(file, line):
                reasons.append(f"{file}:L{line} is not a row of the input files")
            elif (file, line) not in seen:
                reasons.append(f"{file}:L{line} was not shown to you in this investigation; look at it first")
        if reasons or action not in DECISION_ACTIONS:
            return reasons
        subject = params.get("local_account") or params.get("journal")
        behind = issue_rows(issue)
        if not any((file, line) in behind or self.sources.mentions(file, line, subject) for file, line in evidence):
            reasons.append(f"no evidence row is behind {issue['id']} or names {subject}")
        return reasons
