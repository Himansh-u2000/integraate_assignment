"""Gates (the checks between stages) and the issue log.

Every problem becomes an Issue, of one of two kinds:
  RECORD - the problem is inside one item: set it aside, write down why, go on.
  STOP   - the whole result cannot be trusted: write no statements, only
           issues.json and the manifest, and end with exit code 1.
"""

from __future__ import annotations

from dataclasses import dataclass

from .model import Action, Issue, Severity

PASS = "PASS"
STOP = "STOP"


class StopRun(Exception):
    """Raised when a STOP gate fails. The run then writes issues.json and ends."""

    def __init__(self, stage: str) -> None:
        super().__init__(f"run stopped at stage {stage}")
        self.stage = stage


@dataclass(frozen=True)
class GateResult:
    stage: str
    name: str
    result: str
    detail: str
    not_checked: tuple[str, ...] = ()  # parts the gate could not check because an input is null

    def to_json(self) -> dict:
        return {"stage": self.stage, "gate": self.name, "result": self.result, "detail": self.detail,
                "not_checked": list(self.not_checked)}


class IssueLog:
    """Collects issues and gate results in the order they happen.

    That order is fixed because the run is deterministic, so issue ids
    (ISS-001, ISS-002, ...) are the same on every run.
    """

    def __init__(self) -> None:
        self._issues: list[Issue] = []
        self._gates: list[GateResult] = []

    @property
    def issues(self) -> tuple[Issue, ...]:
        return tuple(self._issues)

    @property
    def gates(self) -> tuple[GateResult, ...]:
        return tuple(self._gates)

    def stop_count(self) -> int:
        """How many STOP problems have been recorded so far."""
        return sum(1 for issue in self._issues if issue.severity is Severity.STOP)

    def record(self, *, stage: str, category: str, message: str, action: Action, **details) -> Issue:
        """Note a problem inside one item. The run goes on."""
        return self._add(Severity.RECORD, stage, category, message, action, details)

    def stop_issue(self, *, stage: str, category: str, message: str, **details) -> Issue:
        """Note a problem that blocks the whole run.

        Record every such problem first, then call gate(..., passed=False), so
        one run reports all of them, not just the first.
        """
        return self._add(Severity.STOP, stage, category, message, Action.BLOCKED, details)

    def gate(self, *, stage: str, name: str, passed: bool, detail: str, not_checked=()) -> None:
        """Record a gate result. A failed gate stops the run.

        PASS means nothing it checked was wrong. What it could not check (a null
        input) is listed in not_checked, so a PASS never hides an unchecked part.
        """
        self._gates.append(GateResult(stage, name, PASS if passed else STOP, detail, tuple(not_checked)))
        if not passed:
            raise StopRun(stage)

    def _add(self, severity: Severity, stage: str, category: str, message: str, action: Action, details: dict) -> Issue:
        issue = Issue(
            id=f"ISS-{len(self._issues) + 1:03d}",
            severity=severity,
            stage=stage,
            category=category,
            message=message,
            action=action,
            **details,
        )
        self._issues.append(issue)
        return issue
