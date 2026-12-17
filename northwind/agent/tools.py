"""The investigator's tools: read-only look-ups, and propose.

Every look-up returns rows with their file and line, records them as seen (a
proposal may cite only rows the agent was shown), and passes free text through
the text guard. No tool can write, run the engine or return a whole trial
balance: one call returns at most max_rows rows. Arguments are checked by code
against the same schema the model was given.
"""

from __future__ import annotations

from .config import AgentConfig
from .guard import TextGuard
from .providers import ToolCall
from .sources import CHART_FILE, JOURNALS_FILE, POLICIES_FILE, Sources, Text

ACTIONS = ("map_account", "hold_journal", "post_journal", "keep_flag", "escalate_to_human")

PROPOSE = {
    "name": "propose",
    "description": "Finish the investigation with one action from the fixed menu. A checker tests it; a human decides.",
    "parameters": {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": list(ACTIONS)},
            "entity": {"type": "string", "description": "map_account: US, UK or IN. Otherwise an empty string"},
            "local_account": {"type": "string", "description": "map_account: the entity's own account code. Otherwise an empty string"},
            "group_account": {"type": "string", "description": "map_account: a code from list_group_accounts. Otherwise an empty string"},
            "journal": {"type": "string", "description": "hold_journal and post_journal: like JE-019. Otherwise an empty string"},
            "cause": {"type": "string", "description": "What you found and why this action fits, in plain English (at most 1000 characters)"},
            "evidence": {
                "type": "array",
                "description": "Rows you were shown that support the action (none only for escalate_to_human)",
                "maxItems": 10,
                "items": {
                    "type": "object",
                    "properties": {"file": {"type": "string"}, "line": {"type": "integer"}},
                    "required": ["file", "line"],
                },
            },
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        },
        "required": ["action", "entity", "local_account", "group_account", "journal", "cause", "evidence", "confidence"],
    },
}


def tool_specs(sources: Sources, config: AgentConfig) -> tuple[dict, ...]:
    """The tools, in a fixed order, so every request starts with the same bytes."""
    files = list(sources.csv_files)
    rows = config.max_rows
    return (
        {"name": "get_issue",
         "description": "Read one issue the program recorded: category, treatment, message and source rows.",
         "parameters": {"type": "object", "properties": {"issue_id": {"type": "string", "description": "like ISS-003"}},
                        "required": ["issue_id"]}},
        {"name": "get_rows",
         "description": f"Read rows of a data file by line number (the header is line 1). At most {rows} lines per call.",
         "parameters": {"type": "object", "properties": {
             "file": {"type": "string", "enum": files},
             "lines": {"type": "array", "items": {"type": "integer", "minimum": 2}, "minItems": 1, "maxItems": rows}},
             "required": ["file", "lines"]}},
        {"name": "search_rows",
         "description": f"Find rows of a data file containing a piece of text (not case-sensitive), such as an account code "
                        f"or an invoice number. Returns at most {rows} rows.",
         "parameters": {"type": "object", "properties": {
             "file": {"type": "string", "enum": files},
             "text": {"type": "string", "minLength": 1, "maxLength": 40}},
             "required": ["file", "text"]}},
        {"name": "get_journal",
         "description": "Read one manual journal from adjustments.json: its lines and its status in this run (posted, held or rejected).",
         "parameters": {"type": "object", "properties": {"journal_id": {"type": "string", "description": "like JE-014"}},
                        "required": ["journal_id"]}},
        {"name": "list_group_accounts",
         "description": "List the group chart of accounts (group_coa.csv): code, name, type and statement.",
         "parameters": {"type": "object", "properties": {}}},
        {"name": "read_policy",
         "description": f"Read one numbered policy from group_policies.md (1 to {max(sources.policies, default=1)}).",
         "parameters": {"type": "object", "properties": {
             "number": {"type": "integer", "minimum": 1, "maximum": max(sources.policies, default=1)}},
             "required": ["number"]}},
        PROPOSE,
    )


def issue_view(issue: dict) -> dict:
    return {
        "issue": issue["id"],
        "category": issue["category"],
        "severity": issue["severity"],
        "treatment": issue["action"],
        "file": issue["file"],
        "line": issue["line"],
        "amount": issue["amount"],
        "currency": issue["currency"],
        "refs": issue["refs"],
        "message": Text(issue["message"], capped=False, reader=False),
    }


class Toolbox:
    def __init__(self, sources: Sources, guard: TextGuard, config: AgentConfig, issues: dict[str, dict], specs: tuple[dict, ...]) -> None:
        self.sources = sources
        self.guard = guard
        self.max_rows = config.max_rows
        self.issues = issues
        self.specs = {spec["name"]: spec for spec in specs}
        self.seen: set[tuple[str, int]] = set()

    def run(self, call: ToolCall) -> tuple[dict, bool]:
        """The tool's result, and whether it is an error."""
        spec = self.specs.get(call.name)
        if spec is None or call.name == "propose":
            return {"error": f"there is no tool called {call.name!r}"}, True
        if call.args is None:
            return {"error": "the arguments were not a JSON object"}, True
        args = normalise(call.args)
        problem = check_args(spec["parameters"], args)
        if problem:
            return {"error": problem}, True
        result = getattr(self, "_" + call.name)(**args)
        return self.guard.render(result), "error" in result

    def _get_issue(self, issue_id: str) -> dict:
        issue = self.issues.get(issue_id)
        if issue is None:
            return {"error": f"there is no issue {issue_id}"}
        return issue_view(issue)

    def _get_rows(self, file: str, lines: list[int]) -> dict:
        rows = self.sources.rows(file)
        found, missing = [], []
        for line in dict.fromkeys(lines):
            if line in rows:
                found.append(self.sources.row_view(file, line))
                self.seen.add((file, line))
            else:
                missing.append(line)
        return {"rows": found, "lines_not_found": missing}

    def _search_rows(self, file: str, text: str) -> dict:
        lines = self.sources.search(file, text)
        shown = lines[: self.max_rows]
        self.seen.update((file, line) for line in shown)
        return {"rows": [self.sources.row_view(file, line) for line in shown], "more_matches_not_shown": len(lines) - len(shown)}

    def _get_journal(self, journal_id: str) -> dict:
        if journal_id not in self.sources.journals:
            return {"error": f"there is no journal {journal_id} in {JOURNALS_FILE}"}
        self.seen.update((JOURNALS_FILE, line) for line in self.sources.journal_lines(journal_id))
        return self.sources.journal_view(journal_id)

    def _list_group_accounts(self) -> dict:
        rows = self.sources.rows(CHART_FILE)
        self.seen.update((CHART_FILE, line) for line in rows)
        return {"accounts": [self.sources.row_view(CHART_FILE, line) for line in rows]}

    def _read_policy(self, number: int) -> dict:
        if number not in self.sources.policies:
            return {"error": f"there is no policy {number}"}
        start, text = self.sources.policies[number]
        self.seen.add((POLICIES_FILE, start))
        return {"file": POLICIES_FILE, "line": start, "policy": number, "text": Text(text, capped=False)}


# --- argument checks (the subset of JSON Schema the tools use) ---------------------


def normalise(value):
    """Whole numbers sent as 12.0 become 12."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, dict):
        return {key: normalise(item) for key, item in value.items()}
    if isinstance(value, list):
        return [normalise(item) for item in value]
    return value


def check_args(schema: dict, args: dict, where: str = "arguments") -> str | None:
    properties = schema.get("properties", {})
    unknown = sorted(set(args) - set(properties))
    if unknown:
        return f"{where}: unknown argument(s) {', '.join(unknown)}"
    missing = [key for key in schema.get("required", []) if key not in args]
    if missing:
        return f"{where}: missing {', '.join(missing)}"
    for key, value in args.items():
        problem = _check_value(properties[key], value, key)
        if problem:
            return problem
    return None


def _check_value(spec: dict, value, where: str) -> str | None:
    kind = spec.get("type")
    if kind == "string":
        if not isinstance(value, str):
            return f"{where} must be text"
        if "enum" in spec and value not in spec["enum"]:
            return f"{where} must be one of {', '.join(map(str, spec['enum']))}"
        if not spec.get("minLength", 0) <= len(value) <= spec.get("maxLength", 10**6):
            return f"{where} has the wrong length"
    elif kind == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            return f"{where} must be a whole number"
        if not spec.get("minimum", -10**12) <= value <= spec.get("maximum", 10**12):
            return f"{where} is out of range"
    elif kind == "array":
        if not isinstance(value, list):
            return f"{where} must be a list"
        if not spec.get("minItems", 0) <= len(value) <= spec.get("maxItems", 10**6):
            return f"{where} must have {spec.get('minItems', 0)} to {spec.get('maxItems', 'any number of')} items"
        for n, item in enumerate(value, start=1):
            problem = _check_value(spec["items"], item, f"{where} item {n}")
            if problem:
                return problem
    elif kind == "object":
        if not isinstance(value, dict):
            return f"{where} must be an object"
        return check_args(spec, value, where)
    return None
