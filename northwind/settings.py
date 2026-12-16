"""Settings, read from config/settings.toml.

Only four things may change a number: the data files, decisions/decisions.json,
the settings file and the code. Nothing else is read: no environment variables,
no today's date, no internet. Paths in the settings file are relative to the
repository root; folders given on the command line are relative to where the
command runs.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SETTINGS_FILE = REPO_ROOT / "config" / "settings.toml"

ROUNDING_MODES = ("ROUND_HALF_UP", "ROUND_HALF_EVEN")

_CONTROL_FIGURES_NAME = re.compile(r"control_figures_[a-z]+\.json")
_CURRENCY = re.compile(r"[A-Z]{3}")


class SettingsError(Exception):
    """The settings file is missing or wrong, so the run cannot start."""


@dataclass(frozen=True)
class Settings:
    settings_file: Path
    data_dir: Path
    output_dir: Path
    decisions_file: Path
    input_files: tuple[str, ...]
    fy_start: date
    fy_end: date
    presentation_currency: str
    precision: int
    internal_rounding: str
    report_rounding: str
    report_places: int
    control_figures_file: str


def load_settings(
    path: Path = DEFAULT_SETTINGS_FILE,
    *,
    data_dir: Path | None = None,
    output_dir: Path | None = None,
) -> Settings:
    """Read and check the settings file. Command-line folders override it."""
    path = Path(path).resolve()
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SettingsError(f"settings file not found: {path}") from None
    except tomllib.TOMLDecodeError as exc:
        raise SettingsError(f"{path.name} is not valid TOML: {exc}") from None

    paths = _table(raw, "paths")
    period = _table(raw, "period")
    money = _table(raw, "money")
    report = _table(raw, "report")
    inputs = _table(raw, "inputs")

    fy_start = _date(period, "fy_start")
    fy_end = _date(period, "fy_end")
    if fy_end <= fy_start:
        raise SettingsError("[period] fy_end must be after fy_start")

    currency = _value(period, "presentation_currency", str, "period")
    if not _CURRENCY.fullmatch(currency):
        raise SettingsError("[period] presentation_currency must be a 3-letter code like GBP")

    precision = _value(money, "precision", int, "money")
    if not 28 <= precision <= 100:
        raise SettingsError("[money] precision must be between 28 and 100 digits")
    report_places = _value(money, "report_places", int, "money")
    if not 0 <= report_places <= 6:
        raise SettingsError("[money] report_places must be between 0 and 6")

    control_figures_file = _value(report, "control_figures_file", str, "report")
    if not _CONTROL_FIGURES_NAME.fullmatch(control_figures_file):
        raise SettingsError("[report] control_figures_file must look like control_figures_ab.json")

    return Settings(
        settings_file=path,
        data_dir=_folder(data_dir) if data_dir is not None else _repo_path(paths, "data_dir"),
        output_dir=_folder(output_dir) if output_dir is not None else _repo_path(paths, "output_dir"),
        decisions_file=_repo_path(paths, "decisions_file"),
        input_files=_input_files(inputs),
        fy_start=fy_start,
        fy_end=fy_end,
        presentation_currency=currency,
        precision=precision,
        internal_rounding=_rounding(money, "internal_rounding"),
        report_rounding=_rounding(money, "report_rounding"),
        report_places=report_places,
        control_figures_file=control_figures_file,
    )


def _table(raw: dict, name: str) -> dict:
    table = raw.get(name)
    if not isinstance(table, dict):
        raise SettingsError(f"settings file has no [{name}] section")
    return table


def _value(table: dict, key: str, kind: type, section: str):
    if key not in table:
        raise SettingsError(f"[{section}] {key} is missing")
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, kind):
        raise SettingsError(f"[{section}] {key} must be a {kind.__name__}")
    return value


def _date(table: dict, key: str) -> date:
    text = _value(table, key, str, "period")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise SettingsError(f"[period] {key} must be a date like 2024-12-31") from None


def _rounding(table: dict, key: str) -> str:
    mode = _value(table, key, str, "money")
    if mode not in ROUNDING_MODES:
        raise SettingsError(f"[money] {key} must be one of {', '.join(ROUNDING_MODES)}")
    return mode


def _repo_path(table: dict, key: str) -> Path:
    return (REPO_ROOT / _value(table, key, str, "paths")).resolve()


def _folder(path: Path) -> Path:
    return Path(path).resolve()


def _input_files(inputs: dict) -> tuple[str, ...]:
    files = _value(inputs, "files", list, "inputs")
    names: list[str] = []
    for name in files:
        if not isinstance(name, str) or not name or Path(name).name != name or name in (".", ".."):
            raise SettingsError(f"[inputs] files: {name!r} must be a plain file name")
        if name in names:
            raise SettingsError(f"[inputs] files: {name} is listed twice")
        names.append(name)
    if not names:
        raise SettingsError("[inputs] files must list at least one file")
    return tuple(names)
