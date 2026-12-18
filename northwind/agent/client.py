"""Ask the models in order, within a budget, and keep a record of every request.

A request goes to the first model in config/agent.toml. If that service cannot
answer (no key, an error after retries, a blocked or broken answer), the same
request goes to the next one, and the rest of this investigation stays there.
Every attempt is saved with its request and its answer or error. The saved
file shows exactly what data left the machine, and lets the investigation be
replayed later with no network: in replay each request must equal the saved
one, or the replay stops, because the data, the code or the prompt changed.
"""

from __future__ import annotations

import copy
import json
import time

from .config import AgentConfig
from .providers import Conversation, ProviderError, Turn, make_service


class AgentError(Exception):
    """The agent cannot go on with this investigation."""


class ReplayMismatch(AgentError):
    """A saved run no longer matches what the program would send now."""


class BudgetReached(AgentError):
    """A budget in config/agent.toml was reached."""


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


class Budget:
    """One investigation's limits. The reader's calls have their own limit: the
    code asks for them, one per new batch of free text, so they must not use up
    the investigator's calls. The token budget covers both."""

    def __init__(self, config: AgentConfig) -> None:
        self.max_calls = config.max_calls
        self.max_reader_calls = config.max_reader_calls
        self.token_budget = config.token_budget
        self.calls = 0  # the investigator's
        self.reader_calls = 0
        self.tokens = 0

    def check(self, purpose: str) -> None:
        if purpose == "reader" and self.reader_calls >= self.max_reader_calls:
            raise BudgetReached(f"the budget of {self.max_reader_calls} reader calls was reached")
        if purpose != "reader" and self.calls >= self.max_calls:
            raise BudgetReached(f"the budget of {self.max_calls} model calls was reached")
        if self.tokens >= self.token_budget:
            raise BudgetReached(f"the budget of {self.token_budget:,} tokens was reached")

    def spend(self, tokens: int, purpose: str) -> None:
        if purpose == "reader":
            self.reader_calls += 1
        else:
            self.calls += 1
        self.tokens += tokens


class LiveTransport:
    live = True

    def __init__(self, report=None) -> None:
        self.report = report  # prints one line per model call, so a slow run can be followed
        self.calls = 0

    def send(self, service, body: dict) -> dict:
        self.calls += 1
        start = time.monotonic()
        try:
            answer = service.send(body)
        except ProviderError as exc:
            self._say(f"call {self.calls}: {service.choice.label} failed after {time.monotonic() - start:.0f} s ({exc.kind})")
            raise
        self._say(f"call {self.calls}: {service.choice.label} answered in {time.monotonic() - start:.0f} s")
        return answer

    def _say(self, text: str) -> None:
        if self.report:
            self.report(f"      {text}")

    def finished(self) -> bool:
        return True


class ReplayTransport:
    """Answers from a saved run. Makes no network call."""

    live = False

    def __init__(self, exchanges: list[dict]) -> None:
        self._exchanges = exchanges
        self._next = 0

    def send(self, service, body: dict) -> dict:
        if self._next >= len(self._exchanges):
            raise ReplayMismatch("the saved run has no more requests")
        saved = self._exchanges[self._next]
        self._next += 1
        if (saved["provider"], saved["model"]) != (service.name, service.model) or canonical(saved["request"]) != canonical(body):
            raise ReplayMismatch(f"request {self._next} differs from the saved one")
        if "error" in saved:
            raise ProviderError(saved["error"]["kind"], saved["error"]["message"])
        return saved["response"]

    def finished(self) -> bool:
        return self._next == len(self._exchanges)


class ModelClient:
    def __init__(self, config: AgentConfig, transport, budget: Budget) -> None:
        self.services = [make_service(m, config.max_output_tokens, config.timeout_seconds) for m in config.models]
        self.transport = transport
        self.budget = budget
        self.active = 0
        self.exchanges: list[dict] = []
        self.notes: list[str] = []
        self.used: list[str] = []
        # Kept across calls: once every model has failed, later calls report the
        # real failure, not None.
        self.last_error: ProviderError | None = None

    @property
    def out_of_models(self) -> bool:
        """True once every model has failed: a service outage, not an answer."""
        return self.active >= len(self.services)

    def complete(self, conv: Conversation, tools: tuple[dict, ...], *, purpose: str, json_schema: dict | None = None) -> Turn:
        self.budget.check(purpose)
        while self.active < len(self.services):
            service = self.services[self.active]
            effort = service.choice.reader_effort if purpose == "reader" else service.choice.effort
            body = service.request(conv, tools, effort, json_schema)
            record: dict = {"purpose": purpose, "provider": service.name, "model": service.model, "request": copy.deepcopy(body)}
            try:
                raw = self.transport.send(service, body)
                record["response"] = raw
                turn = service.parse(raw, body)
            except ProviderError as exc:
                record["error" if "response" not in record else "answer_unusable"] = {"kind": exc.kind, "message": exc.message}
                self.exchanges.append(record)
                self.active += 1
                then = "; the next model is used from here on" if self.active < len(self.services) else ""
                self.notes.append(f"{service.label} could not answer ({exc.kind}: {exc.message}){then}")
                self.last_error = exc
                continue
            self.exchanges.append(record)
            self.budget.spend(turn.tokens, purpose)
            if service.label not in self.used:
                self.used.append(service.label)
            return turn
        raise AgentError(f"no model could answer (last error: {self.last_error})")
