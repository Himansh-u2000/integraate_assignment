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
from decimal import Decimal, InvalidOperation
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SETTINGS_FILE = REPO_ROOT / "config" / "settings.toml"

ROUNDING_MODES = ("ROUND_HALF_UP", "ROUND_HALF_EVEN")

_CONTROL_FIGURES_NAME = re.compile(r"control_figures_[a-z]+\.json")
_CURRENCY = re.compile(r"[A-Z]{3}")
_KEYWORD = re.compile(r"[a-z]+( [a-z]+)*")

GROUP_TYPES = ("Asset", "Liability", "Equity", "Revenue", "Expense")

# Statement sections the code knows how to present.
BALANCE_SHEET_SECTIONS = (
    "non_current_assets", "current_assets", "current_liabilities", "non_current_liabilities", "liabilities",
    "equity", "non_controlling_interest",
)
# The profit and loss sections, in this order; subtotals fall after some of them.
PROFIT_AND_LOSS_SECTIONS = ("revenue", "cost_of_sales", "operating_expenses", "finance_costs", "foreign_exchange", "income_tax")

# The group accounts later stages post to, and the type each must have.
ACCOUNT_ROLES = {
    "share_capital": "Equity",
    "retained_earnings": "Equity",
    "translation_reserve": "Equity",
    "non_controlling_interest": "Equity",
    "goodwill": "Asset",
    "fx_differences": "Expense",
    "intercompany_receivable": "Asset",
    "intercompany_payable": "Liability",
    "intercompany_income": "Revenue",
    "intercompany_expense": "Expense",
}


class SettingsError(Exception):
    """The settings file is missing or wrong, so the run cannot start."""


@dataclass(frozen=True)
class MeaningRule:
    """A keyword in a local account name, and the group account types it allows."""

    keyword: str
    group_types: tuple[str, ...]
    pattern: re.Pattern

    def matches(self, name: str) -> bool:
        return self.pattern.search(name) is not None


@dataclass(frozen=True)
class InstructionPattern:
    name: str
    pattern: re.Pattern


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
    accounts: tuple[tuple[str, str], ...]  # (role, group account code)
    chart_file: str
    map_files: tuple[tuple[str, str], ...]  # (entity id, map file)
    group_code_entities: tuple[str, ...]
    meaning_rules: tuple[MeaningRule, ...]
    cash_name: re.Pattern | None  # names of local bank and cash accounts; None: not checked
    journals_file: str
    instruction_patterns: tuple[InstructionPattern, ...]
    rates_file: str
    prior_year_file: str
    recheck_tolerance: Decimal
    investments: tuple[tuple[str, str], ...]  # (subsidiary id, group account in the parent's books)
    investment_without_rate_equals_share_capital: bool
    nci_shares_translation_difference: bool
    intercompany_file: str
    subledger_file: str
    in_transit_days: int
    subledger_accounts: tuple[tuple[str, str], ...]  # (ledger name in the file, group account)
    balance_sheet_layout: tuple[tuple[str, tuple[str, ...]], ...]  # (section, group accounts in order)
    profit_and_loss_layout: tuple[tuple[str, tuple[str, ...]], ...]

    def account(self, role: str) -> str:
        return dict(self.accounts)[role]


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
    accounts = _table(raw, "accounts")
    mapping = _table(raw, "mapping")
    journals = _table(raw, "journals")
    translation = _table(raw, "translation")
    investments = _table(raw, "investments")
    assumptions = _table(raw, "assumptions")
    consolidation = _table(raw, "consolidation")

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

    input_files = _input_files(inputs)

    def listed(section: str, key: str, name: str) -> str:
        if name not in input_files:
            raise SettingsError(f"[{section}] {key}: {name} is not in the [inputs] files list")
        return name

    chart_file = listed("mapping", "chart_file", _value(mapping, "chart_file", str, "mapping"))
    map_table = _value(mapping, "map_files", dict, "mapping")
    map_files = []
    for entity, name in sorted(map_table.items()):
        if not isinstance(name, str):
            raise SettingsError(f"[mapping] map_files: the file for {entity} must be a file name")
        map_files.append((entity, listed("mapping", "map_files", name)))
    group_code_entities = _value(mapping, "group_code_entities", list, "mapping")
    if not all(isinstance(e, str) and e for e in group_code_entities):
        raise SettingsError("[mapping] group_code_entities must be a list of entity ids")
    both = sorted(set(group_code_entities) & set(map_table))
    if both:
        raise SettingsError(f"[mapping] {', '.join(both)} cannot have a map file and also use group codes")
    journals_file = listed("journals", "file", _value(journals, "file", str, "journals"))
    rates_file = listed("translation", "rates_file", _value(translation, "rates_file", str, "translation"))
    prior_year_file = listed("translation", "prior_year_file", _value(translation, "prior_year_file", str, "translation"))
    tolerance_text = _value(translation, "recheck_tolerance", str, "translation")
    try:
        tolerance = Decimal(tolerance_text)
    except InvalidOperation:
        raise SettingsError("[translation] recheck_tolerance must be a number written as text") from None
    if not Decimal(0) < tolerance <= Decimal("0.01"):
        raise SettingsError("[translation] recheck_tolerance must be above 0 and at most 0.01")
    investment_accounts = []
    for entity, code in sorted(investments.items()):
        if not isinstance(code, str) or not code:
            raise SettingsError(f"[investments] {entity} must name a group account")
        investment_accounts.append((entity, code))
    if len({code for _, code in investment_accounts}) != len(investment_accounts):
        raise SettingsError("[investments] each subsidiary needs its own account")
    intercompany_file = listed("consolidation", "intercompany_file", _value(consolidation, "intercompany_file", str, "consolidation"))
    subledger_file = listed("consolidation", "subledger_file", _value(consolidation, "subledger_file", str, "consolidation"))
    in_transit_days = consolidation.get("in_transit_days")
    if isinstance(in_transit_days, bool) or not isinstance(in_transit_days, int) or not 0 <= in_transit_days <= 366:
        raise SettingsError("[consolidation] in_transit_days must be a whole number of days from 0 to 366")
    subledger_table = _value(consolidation, "subledger_accounts", dict, "consolidation")
    subledger_accounts = []
    for ledger, code in sorted(subledger_table.items()):
        if not isinstance(code, str) or not code:
            raise SettingsError(f"[consolidation.subledger_accounts] {ledger!r} must name a group account")
        subledger_accounts.append((ledger, code))
    statements = _table(raw, "statements")
    balance_sheet_layout = _layout(statements, "balance_sheet", BALANCE_SHEET_SECTIONS)
    sections = [name for name, _ in balance_sheet_layout]
    for needed in ("equity", "non_controlling_interest"):
        if needed not in sections:
            raise SettingsError(f"[statements.balance_sheet] needs a {needed} section")
    profit_and_loss_layout = _layout(statements, "profit_and_loss", PROFIT_AND_LOSS_SECTIONS)
    if tuple(name for name, _ in profit_and_loss_layout) != PROFIT_AND_LOSS_SECTIONS:
        raise SettingsError(f"[statements.profit_and_loss] must have exactly these sections, in this order: {', '.join(PROFIT_AND_LOSS_SECTIONS)}")
    known_assumptions = {"investment_without_rate_equals_share_capital", "nci_shares_translation_difference"}
    if set(assumptions) != known_assumptions:
        raise SettingsError(f"[assumptions] must set exactly {', '.join(sorted(known_assumptions))}")

    return Settings(
        settings_file=path,
        data_dir=_folder(data_dir) if data_dir is not None else _repo_path(paths, "data_dir"),
        output_dir=_folder(output_dir) if output_dir is not None else _repo_path(paths, "output_dir"),
        decisions_file=_repo_path(paths, "decisions_file"),
        input_files=input_files,
        fy_start=fy_start,
        fy_end=fy_end,
        presentation_currency=currency,
        precision=precision,
        internal_rounding=_rounding(money, "internal_rounding"),
        report_rounding=_rounding(money, "report_rounding"),
        report_places=report_places,
        control_figures_file=control_figures_file,
        accounts=_accounts(accounts),
        chart_file=chart_file,
        map_files=tuple(map_files),
        group_code_entities=tuple(group_code_entities),
        meaning_rules=_meaning_rules(mapping),
        cash_name=_cash_name(mapping),
        journals_file=journals_file,
        instruction_patterns=_instruction_patterns(journals),
        rates_file=rates_file,
        prior_year_file=prior_year_file,
        recheck_tolerance=tolerance,
        investments=tuple(investment_accounts),
        investment_without_rate_equals_share_capital=_switch(assumptions, "investment_without_rate_equals_share_capital", "assumptions"),
        nci_shares_translation_difference=_switch(assumptions, "nci_shares_translation_difference", "assumptions"),
        intercompany_file=intercompany_file,
        subledger_file=subledger_file,
        in_transit_days=in_transit_days,
        subledger_accounts=tuple(subledger_accounts),
        balance_sheet_layout=balance_sheet_layout,
        profit_and_loss_layout=profit_and_loss_layout,
    )


def _layout(statements: dict, name: str, known: tuple[str, ...]) -> tuple[tuple[str, tuple[str, ...]], ...]:
    table = _value(statements, name, dict, "statements")
    layout = []
    for section, codes in table.items():
        if section not in known:
            raise SettingsError(f"[statements.{name}] {section!r} is not a known section ({', '.join(known)})")
        if not isinstance(codes, list) or not codes or not all(isinstance(code, str) and code for code in codes):
            raise SettingsError(f"[statements.{name}] {section} must be a list of group account codes")
        layout.append((section, tuple(codes)))
    return tuple(layout)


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


def _switch(table: dict, key: str, section: str) -> bool:
    """A true/false setting. Only true or false: not 1, 0 or "yes"."""
    value = table.get(key)
    if not isinstance(value, bool):
        raise SettingsError(f"[{section}] {key} must be true or false")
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


def _accounts(table: dict) -> tuple[tuple[str, str], ...]:
    missing = [role for role in ACCOUNT_ROLES if role not in table]
    unknown = [role for role in table if role not in ACCOUNT_ROLES]
    if missing or unknown:
        raise SettingsError(f"[accounts] must name exactly {', '.join(ACCOUNT_ROLES)}")
    codes = [_value(table, role, str, "accounts") for role in ACCOUNT_ROLES]
    if len(set(codes)) != len(codes):
        raise SettingsError("[accounts] each role needs its own group account")
    return tuple(zip(ACCOUNT_ROLES, codes))


def _cash_name(mapping: dict) -> re.Pattern | None:
    keywords = mapping.get("cash_keywords", [])
    if not isinstance(keywords, list) or not all(isinstance(k, str) and _KEYWORD.fullmatch(k) for k in keywords):
        raise SettingsError("[mapping] cash_keywords must be a list of lower-case words")
    if not keywords:
        return None
    # Whole words, optional plural "s", any case: the same matching as the meaning rules.
    return re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(k) for k in keywords) + r")s?(?![a-z0-9])", re.IGNORECASE)


def _meaning_rules(mapping: dict) -> tuple[MeaningRule, ...]:
    tables = _value(mapping, "meaning_rules", list, "mapping")
    rules: list[MeaningRule] = []
    for table in tables:
        if not isinstance(table, dict) or set(table) != {"keywords", "group_types"}:
            raise SettingsError("[[mapping.meaning_rules]] each rule needs keywords and group_types, nothing else")
        types = table["group_types"]
        if not isinstance(types, list) or not types or not all(t in GROUP_TYPES for t in types):
            raise SettingsError(f"[[mapping.meaning_rules]] group_types must be from {', '.join(GROUP_TYPES)}")
        keywords = table["keywords"]
        if not isinstance(keywords, list) or not keywords:
            raise SettingsError("[[mapping.meaning_rules]] keywords must be a non-empty list")
        for keyword in keywords:
            if not isinstance(keyword, str) or not _KEYWORD.fullmatch(keyword):
                raise SettingsError(f"[[mapping.meaning_rules]] keyword {keyword!r} must be lower-case words")
            if any(rule.keyword == keyword for rule in rules):
                raise SettingsError(f"[[mapping.meaning_rules]] keyword {keyword!r} is listed twice")
            # Whole words, optional plural "s", any case.
            pattern = re.compile(r"(?<![a-z0-9])" + re.escape(keyword) + r"s?(?![a-z0-9])", re.IGNORECASE)
            rules.append(MeaningRule(keyword, tuple(types), pattern))
    return tuple(rules)


def _instruction_patterns(journals: dict) -> tuple[InstructionPattern, ...]:
    tables = _value(journals, "instruction_patterns", list, "journals")
    patterns = []
    for table in tables:
        if not isinstance(table, dict) or set(table) != {"name", "pattern"}:
            raise SettingsError("[[journals.instruction_patterns]] each entry needs name and pattern, nothing else")
        name, text = table["name"], table["pattern"]
        if not isinstance(name, str) or not name or not isinstance(text, str) or not text:
            raise SettingsError("[[journals.instruction_patterns]] name and pattern must be text")
        try:
            patterns.append(InstructionPattern(name, re.compile(text)))
        except re.error as exc:
            raise SettingsError(f"[[journals.instruction_patterns]] {name!r}: not a valid pattern ({exc})") from None
    if not patterns:
        raise SettingsError("[[journals.instruction_patterns]] at least one pattern is needed")
    return tuple(patterns)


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
