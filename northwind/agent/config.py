"""config/agent.toml: the models, the budgets and which issues the agent works on.

The engine never reads this file, so nothing in it can change a figure.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from ..fingerprint import fingerprint_bytes
from ..settings import REPO_ROOT

DEFAULT_AGENT_FILE = REPO_ROOT / "config" / "agent.toml"
# Thinking levels each service accepts in this program.
EFFORTS = {
    "gemini": ("low", "medium", "high", "xhigh"),
    "openrouter": ("low", "medium", "high", "xhigh", "max"),
}


class AgentConfigError(Exception):
    pass


@dataclass(frozen=True)
class ModelChoice:
    provider: str
    model: str
    effort: str
    reader_effort: str
    api_key_env: str
    data_collection: str  # openrouter only: "deny" = providers that do not store or train on prompts
    zdr: bool  # openrouter only: zero-data-retention endpoints only
    max_output_tokens: int | None  # this model only; None = the [agent] value

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"


@dataclass(frozen=True)
class AgentConfig:
    models: tuple[ModelChoice, ...]
    categories: tuple[str, ...]
    independent_runs: int
    max_calls: int
    max_reader_calls: int
    max_output_tokens: int
    token_budget: int
    max_tries: int
    max_rows: int
    max_plain_text: int
    personal_fields: tuple[str, ...]
    timeout_seconds: int
    runs_dir: Path
    fingerprint: str  # of the file: a saved run is reused only with the same settings


def load_agent_config(path: Path = DEFAULT_AGENT_FILE) -> AgentConfig:
    path = Path(path)
    try:
        data = path.read_bytes()
        table = tomllib.loads(data.decode("utf-8"))["agent"]
    except FileNotFoundError:
        raise AgentConfigError(f"{path} not found") from None
    except (KeyError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise AgentConfigError(f"{path.name} needs a valid [agent] section ({exc})") from None

    def number(key: str, low: int, high: int) -> int:
        value = table.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise AgentConfigError(f"[agent] {key} must be a whole number from {low} to {high}")
        return value

    def texts(key: str) -> tuple[str, ...]:
        value = table.get(key)
        if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
            raise AgentConfigError(f"[agent] {key} must be a list of text")
        return tuple(value)

    runs_dir = table.get("runs_dir")
    if not isinstance(runs_dir, str) or not runs_dir:
        raise AgentConfigError("[agent] runs_dir must be a folder name")
    runs_path = Path(runs_dir)
    return AgentConfig(
        models=_models(table.get("models")),
        categories=texts("categories"),
        independent_runs=number("independent_runs", 1, 5),
        max_calls=number("max_calls", 2, 200),
        max_reader_calls=number("max_reader_calls", 1, 500),
        max_output_tokens=number("max_output_tokens", 256, 200000),
        token_budget=number("token_budget", 1000, 10_000_000),
        max_tries=number("max_tries", 1, 10),
        max_rows=number("max_rows", 1, 200),
        max_plain_text=number("max_plain_text", 0, 1000),
        personal_fields=texts("personal_fields"),
        timeout_seconds=number("timeout_seconds", 10, 3600),
        runs_dir=runs_path if runs_path.is_absolute() else REPO_ROOT / runs_path,
        fingerprint=fingerprint_bytes(data),
    )


def _models(entries: object) -> tuple[ModelChoice, ...]:
    if not isinstance(entries, list) or not entries:
        raise AgentConfigError("[[agent.models]] must list at least one model")
    models = []
    for number, entry in enumerate(entries, start=1):
        where = f"[[agent.models]] {number}"
        if not isinstance(entry, dict):
            raise AgentConfigError(f"{where} must be a table")
        provider = entry.get("provider")
        if provider not in EFFORTS:
            raise AgentConfigError(f"{where}: provider must be one of {', '.join(EFFORTS)}")
        allowed = {"provider", "model", "effort", "reader_effort", "api_key_env", "max_output_tokens"}
        if provider == "openrouter":
            allowed |= {"data_collection", "zdr"}
        unknown = sorted(set(entry) - allowed)
        if unknown:
            raise AgentConfigError(f"{where}: unknown setting(s) {', '.join(unknown)}")
        for key in ("model", "api_key_env"):
            if not isinstance(entry.get(key), str) or not entry[key]:
                raise AgentConfigError(f"{where}: {key} must be text")
        for key in ("effort", "reader_effort"):
            if entry.get(key) not in EFFORTS[provider]:
                raise AgentConfigError(f"{where}: {key} must be one of {', '.join(EFFORTS[provider])} for {provider}")
        data_collection = entry.get("data_collection", "deny")
        if data_collection not in ("deny", "allow"):
            raise AgentConfigError(f"{where}: data_collection must be deny or allow")
        zdr = entry.get("zdr", False)
        if not isinstance(zdr, bool):
            raise AgentConfigError(f"{where}: zdr must be true or false")
        limit = entry.get("max_output_tokens")
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or not 256 <= limit <= 200000):
            raise AgentConfigError(f"{where}: max_output_tokens must be a whole number from 256 to 200000")
        models.append(ModelChoice(provider, entry["model"], entry["effort"], entry["reader_effort"],
                                  entry["api_key_env"], data_collection, zdr, limit))
    return tuple(models)
