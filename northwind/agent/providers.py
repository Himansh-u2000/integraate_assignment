"""The two model services, over plain HTTPS (standard library only).

Gemini (Interactions API) is asked first; OpenRouter is the fallback. Each
class turns the shared conversation into its own request body, and its answer
back into a Turn. The API key travels only in a request header: it is never
part of the body, so the saved requests in agent_runs/ hold no secret.
"""

from __future__ import annotations

import json
import os
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from ..settings import REPO_ROOT
from .config import ModelChoice

RETRY_STATUS = {408, 429, 500, 502, 503, 504, 524, 529}
ATTEMPTS = 4  # one try and three retries for errors that may pass
WAITS = (2, 5, 15)  # seconds before each retry: a short network or DNS blip passes


class ProviderError(Exception):
    """One service could not answer. kind says why; the next model is then tried."""

    def __init__(self, kind: str, message: str) -> None:
        super().__init__(f"{kind}: {message}")
        self.kind = kind
        self.message = message


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    args: dict | None  # None when the model sent arguments that are not a JSON object


@dataclass(frozen=True)
class Turn:
    text: str
    tool_calls: tuple[ToolCall, ...]
    stop: str  # "tool_use", "end" or "max_tokens"
    tokens: int
    native: dict  # the answer in the service's own form, sent back unchanged next time


@dataclass
class Conversation:
    """The history in a form shared by both services.

    {"role": "user", "text": ...}
    {"role": "assistant", "text": ..., "tool_calls": [{"id", "name", "args"}], "native": {...}}
    {"role": "tool", "results": [{"id", "name", "content": {...}, "is_error": bool}]}
    """

    system: str
    messages: list = field(default_factory=list)

    def add_user(self, text: str) -> None:
        self.messages.append({"role": "user", "text": text})

    def add_turn(self, turn: Turn) -> None:
        calls = [{"id": c.id, "name": c.name, "args": c.args} for c in turn.tool_calls]
        self.messages.append({"role": "assistant", "text": turn.text, "tool_calls": calls, "native": turn.native})

    def add_results(self, results: list[dict]) -> None:
        self.messages.append({"role": "tool", "results": results})


def api_key(name: str) -> str | None:
    """The key from the environment, or from a .env file in the repository folder."""
    value = os.environ.get(name, "").strip()
    if value:
        return value
    path = REPO_ROOT / ".env"
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, rest = line.strip().partition("=")
        if sep and key.strip().removeprefix("export ").strip() == name:
            return rest.strip().strip("'\"") or None
    return None


def post_json(url: str, headers: dict[str, str], body: dict, timeout: int) -> dict:
    data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    for attempt in range(ATTEMPTS):
        wait = WAITS[min(attempt, len(WAITS) - 1)]
        request = urllib.request.Request(url, data=data, method="POST",
                                         headers={**headers, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            message = _error_message(exc.read())
            if exc.code in RETRY_STATUS and attempt + 1 < ATTEMPTS:
                after = exc.headers.get("Retry-After", "")
                time.sleep(min(int(after), 30) if after.isdigit() else wait)
                continue
            kind = ("auth" if exc.code in (401, 403) else "credit" if exc.code == 402 else
                    "rate_limit" if exc.code == 429 else "server" if exc.code >= 500 else "bad_request")
            raise ProviderError(kind, f"HTTP {exc.code}: {message}") from None
        except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError) as exc:
            if attempt + 1 < ATTEMPTS:
                time.sleep(wait)
                continue
            raise ProviderError("network", str(getattr(exc, "reason", exc))) from None
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ProviderError("bad_answer", "the answer was not JSON") from None
    raise ProviderError("network", "no answer")  # not reached


def _error_message(raw: bytes) -> str:
    try:
        body = json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return raw[:300].decode("utf-8", "replace")
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        return str(error.get("message") or error)[:500]
    return str(error or body)[:500]


class _Service:
    name = ""

    def __init__(self, choice: ModelChoice, max_output_tokens: int, timeout: int) -> None:
        self.choice = choice
        self.model = choice.model
        self.max_output_tokens = choice.max_output_tokens or max_output_tokens
        self.timeout = timeout

    @property
    def label(self) -> str:
        return self.choice.label

    def _key(self) -> str:
        key = api_key(self.choice.api_key_env)
        if not key:
            raise ProviderError("no_key", f"{self.choice.api_key_env} is not set (environment or .env)")
        return key


class Gemini(_Service):
    """Gemini Interactions API, stateless: the whole history goes in every request, and store is false."""

    name = "gemini"
    URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
    _INPUT_STEPS = {"user_input", "function_result", "system_input"}

    def request(self, conv: Conversation, tools: tuple[dict, ...], effort: str, json_schema: dict | None) -> dict:
        body: dict = {"model": self.model, "system_instruction": conv.system, "input": self._steps(conv)}
        if tools:
            body["tools"] = [{"type": "function", "name": t["name"], "description": t["description"],
                              "parameters": t["parameters"]} for t in tools]
        body["generation_config"] = {"thinking_level": effort, "max_output_tokens": self.max_output_tokens}
        if json_schema is not None:
            body["response_format"] = {"type": "text", "mime_type": "application/json", "schema": json_schema}
        body["store"] = False  # Google keeps no copy for later retrieval
        return body

    def _steps(self, conv: Conversation) -> list[dict]:
        steps: list[dict] = []
        for m in conv.messages:
            if m["role"] == "user":
                steps.append({"type": "user_input", "content": [{"type": "text", "text": m["text"]}]})
            elif m["role"] == "assistant":
                if m["native"].get("provider") == self.name:
                    steps.extend(m["native"]["steps"])  # thought steps and signatures, exactly as received
                    continue
                if m["text"]:
                    steps.append({"type": "model_output", "content": [{"type": "text", "text": m["text"]}]})
                steps.extend({"type": "function_call", "id": c["id"], "name": c["name"], "arguments": c["args"] or {}}
                             for c in m["tool_calls"])
            else:
                steps.extend({"type": "function_result", "call_id": r["id"], "name": r["name"],
                              "result": r["content"], "is_error": r["is_error"]} for r in m["results"])
        return steps

    def send(self, body: dict) -> dict:
        return post_json(self.URL, {"x-goog-api-key": self._key()}, body, self.timeout)

    def parse(self, raw: dict, body: dict) -> Turn:
        status = raw.get("status")
        if status in ("failed", "cancelled"):
            errors = "; ".join(str(e.get("message", e)) for e in raw.get("errors") or []) or "no reason given"
            raise ProviderError("server", f"interaction {status}: {errors}")
        if status not in ("completed", "requires_action", "incomplete"):
            raise ProviderError("bad_answer", f"unexpected interaction status {status!r}")
        steps = raw.get("steps") or []
        sent = body.get("input") or []
        if sent and steps[: len(sent)] == sent:  # in case the service echoes the history
            steps = steps[len(sent):]
        own = [s for s in steps if isinstance(s, dict) and s.get("type") not in self._INPUT_STEPS]
        text = "".join(c.get("text", "") for s in own if s.get("type") == "model_output"
                       for c in s.get("content") or [] if c.get("type") == "text")
        calls = tuple(
            ToolCall(s.get("id") or f"local-{n}", s.get("name", ""), s["arguments"] if isinstance(s.get("arguments"), dict) else None)
            for n, s in enumerate(s for s in own if s.get("type") == "function_call")
        )
        usage = raw.get("usage") or {}
        tokens = usage.get("total_tokens") or sum(int(usage.get(k) or 0) for k in (
            "total_input_tokens", "total_output_tokens", "total_thought_tokens", "total_tool_use_tokens"))
        stop = "max_tokens" if status == "incomplete" else "tool_use" if calls else "end"
        return Turn(text, calls, stop, int(tokens), {"provider": self.name, "steps": own})


class OpenRouter(_Service):
    """OpenRouter chat completions (OpenAI-style), restricted to providers that keep no data."""

    name = "openrouter"
    URL = "https://openrouter.ai/api/v1/chat/completions"

    def request(self, conv: Conversation, tools: tuple[dict, ...], effort: str, json_schema: dict | None) -> dict:
        provider: dict = {"data_collection": self.choice.data_collection, "require_parameters": True}
        if self.choice.zdr:
            provider["zdr"] = True
        body: dict = {"model": self.model, "messages": self._messages(conv), "max_tokens": self.max_output_tokens,
                      "reasoning": {"effort": effort}, "provider": provider}
        if tools:
            body["tools"] = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                               "parameters": t["parameters"]}} for t in tools]
        if json_schema is not None:
            body["response_format"] = {"type": "json_schema",
                                       "json_schema": {"name": "answer", "strict": True, "schema": json_schema}}
        return body

    def _messages(self, conv: Conversation) -> list[dict]:
        messages: list[dict] = [{"role": "system", "content": conv.system}]
        for m in conv.messages:
            if m["role"] == "user":
                messages.append({"role": "user", "content": m["text"]})
            elif m["role"] == "assistant":
                if m["native"].get("provider") == self.name:
                    messages.append(m["native"]["message"])  # reasoning details exactly as received
                    continue
                message: dict = {"role": "assistant", "content": m["text"] or None}
                if m["tool_calls"]:
                    message["tool_calls"] = [
                        {"id": c["id"], "type": "function",
                         "function": {"name": c["name"], "arguments": json.dumps(c["args"] or {}, ensure_ascii=False, sort_keys=True)}}
                        for c in m["tool_calls"]]
                messages.append(message)
            else:
                messages.extend({"role": "tool", "tool_call_id": r["id"],
                                 "content": json.dumps(r["content"], ensure_ascii=False, sort_keys=True)} for r in m["results"])
        return messages

    def send(self, body: dict) -> dict:
        return post_json(self.URL, {"Authorization": f"Bearer {self._key()}"}, body, self.timeout)

    def parse(self, raw: dict, body: dict) -> Turn:
        if raw.get("error"):
            raise ProviderError("server", _error_message(json.dumps(raw).encode("utf-8")))
        choices = raw.get("choices") or []
        if not choices:
            raise ProviderError("bad_answer", "the answer has no choices")
        choice = choices[0]
        message = choice.get("message") or {}
        finish = choice.get("finish_reason")
        if finish == "error":
            raise ProviderError("server", "the provider stopped with an error")
        if finish == "content_filter":
            raise ProviderError("blocked", "the provider's content filter stopped the answer")
        calls = []
        for n, call in enumerate(message.get("tool_calls") or []):
            function = call.get("function") or {}
            try:
                args = json.loads(function.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = None
            calls.append(ToolCall(call.get("id") or f"local-{n}", function.get("name", ""), args if isinstance(args, dict) else None))
        content = message.get("content")
        text = content if isinstance(content, str) else "".join(
            part.get("text", "") for part in content or [] if isinstance(part, dict))
        native: dict = {"role": "assistant", "content": content}
        if message.get("tool_calls"):
            native["tool_calls"] = message["tool_calls"]
        if message.get("reasoning_details"):
            native["reasoning_details"] = message["reasoning_details"]
        elif message.get("reasoning"):
            native["reasoning"] = message["reasoning"]
        usage = raw.get("usage") or {}
        tokens = int(usage.get("total_tokens") or int(usage.get("prompt_tokens") or 0) + int(usage.get("completion_tokens") or 0))
        stop = "max_tokens" if finish == "length" else "tool_use" if calls else "end"
        return Turn(text, tuple(calls), stop, tokens, {"provider": self.name, "message": native})


SERVICES = {"gemini": Gemini, "openrouter": OpenRouter}


def make_service(choice: ModelChoice, max_output_tokens: int, timeout: int) -> Gemini | OpenRouter:
    return SERVICES[choice.provider](choice, max_output_tokens, timeout)
