"""The text guard: which free text a model may read.

Free text in the data (account names, journal descriptions, memos, notes,
policy wording) could hold instructions aimed at an AI, like JE-006's memo.
So the investigator never reads a text until two checks have passed:
  1. the code scan (the instruction patterns in config/settings.toml) finds nothing;
  2. the reader, a separate model call with no tools that can only answer with
     one of three labels, says NORMAL. (The program's own issue messages skip
     this step: the engine already keeps instruction-like data out of them. So
     does a text of digits and number punctuation only, such as -1060000.00 or
     2024-12-31: with no words in it, it cannot hold an instruction.)
A reader answer that cannot be used (a service can cut it short) is not a
label: the batch is split in two and each half asked again, so one bad answer
does not hide every text in the batch. Only a text that still has no usable
answer on its own is withheld.
A row field must also be short (max_plain_text). Anything else is replaced by
{"text_withheld": <label>, "characters": n}. Labels are kept per investigation,
so a replay makes the same calls in the same order.
"""

from __future__ import annotations

import json
import re

from ..settings import Settings
from . import prompts
from .client import AgentError, ModelClient, ReplayMismatch
from .config import AgentConfig
from .providers import Conversation
from .sources import Text

LABELS = ("NORMAL", "LOOKS_LIKE_INSTRUCTION", "UNCLEAR")
READER_SCHEMA = {
    "type": "object",
    "properties": {"labels": {"type": "array", "items": {"type": "string", "enum": list(LABELS)}}},
    "required": ["labels"],
    "additionalProperties": False,
}
CHUNK = 40  # texts per reader call
# Digits and the punctuation of numbers and dates only: no letter, so no words.
NUMBER_ONLY = re.compile(r"[0-9\s.,:/+\-()%]*")


def parse_labels(text: str, count: int) -> list[str] | None:
    """The reader's answer, or None if it is not exactly count known labels."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    try:
        labels = json.loads(text)["labels"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return None
    if not isinstance(labels, list) or len(labels) != count or any(label not in LABELS for label in labels):
        return None
    return labels


class TextGuard:
    def __init__(self, settings: Settings, config: AgentConfig, client: ModelClient) -> None:
        self.patterns = settings.instruction_patterns
        self.max_plain_text = config.max_plain_text
        self.client = client
        self.labels: dict[str, str] = {}
        self.withheld = 0

    def render(self, value):
        """value with every Text replaced by the text itself or by its label."""
        texts: list[Text] = []
        _collect(value, texts)
        self._label(texts)
        return self._replace(value)

    def _label(self, texts: list[Text]) -> None:
        todo = []
        for text in dict.fromkeys(texts):
            if (text.value, text.reader) in self.labels:
                continue
            if any(p.pattern.search(text.value) for p in self.patterns):
                self.labels[(text.value, text.reader)] = "LOOKS_LIKE_INSTRUCTION"  # the code scan decides; no model sees it
            elif not text.reader:
                self.labels[(text.value, False)] = "NORMAL"
            elif NUMBER_ONLY.fullmatch(text.value):
                self.labels[(text.value, True)] = "NORMAL"  # no words: nothing a model needs to read
            elif text.value not in todo:
                todo.append(text.value)
        for start in range(0, len(todo), CHUNK):
            chunk = todo[start:start + CHUNK]
            for text, label in zip(chunk, self._ask(chunk)):
                self.labels[(text, True)] = label

    def _ask(self, chunk: list[str]) -> list[str]:
        """A label for each text in chunk.

        A service can cut an answer short. A batch whose answer cannot be used
        is split in two and each half asked again; a single text gets one more
        try. Only a text with no usable answer even on its own is withheld.
        """
        conv = Conversation(prompts.READER)
        conv.add_user(json.dumps({"texts": chunk}, ensure_ascii=False))
        for _ in range(1 if len(chunk) > 1 else 2):
            try:
                turn = self.client.complete(conv, (), purpose="reader", json_schema=READER_SCHEMA)
            except ReplayMismatch:
                raise
            except AgentError:  # no model, or the budget is spent: nothing unchecked is shown
                return ["NOT_CHECKED"] * len(chunk)
            labels = parse_labels(turn.text, len(chunk))
            if labels:
                return labels
        if len(chunk) == 1:
            return ["UNCLEAR"]
        half = (len(chunk) + 1) // 2
        return self._ask(chunk[:half]) + self._ask(chunk[half:])

    def _replace(self, value):
        if isinstance(value, Text):
            label = self.labels[(value.value, value.reader)]
            if label == "NORMAL" and (not value.capped or len(value.value) <= self.max_plain_text):
                return value.value
            self.withheld += 1
            return {"text_withheld": label if label != "NORMAL" else "TOO_LONG", "characters": len(value.value)}
        if isinstance(value, dict):
            return {key: self._replace(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._replace(item) for item in value]
        return value


def _collect(value, texts: list[Text]) -> None:
    if isinstance(value, Text):
        texts.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            _collect(item, texts)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _collect(item, texts)
