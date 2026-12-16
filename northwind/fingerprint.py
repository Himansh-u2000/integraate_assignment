"""Fingerprints (SHA-256) of inputs, outputs and code.

A fingerprint is a short code worked out from a file's content: change one
character and the fingerprint changes. Windows and macOS/Linux end lines
differently (CRLF vs LF), so CRLF is read as LF before hashing. The same values
then give the same fingerprint on every machine.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent


def fingerprint_bytes(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def text_fingerprint(path: Path) -> str:
    return fingerprint_bytes(Path(path).read_bytes())


def code_fingerprint(package_dir: Path = PACKAGE_DIR) -> str:
    """One fingerprint for all of the engine's Python files.

    It goes in the run manifest, so it is always clear which code made the
    outputs. It needs no Git, so it also works on a downloaded copy.
    """
    digest = hashlib.sha256()
    files = [p for p in package_dir.rglob("*.py") if "__pycache__" not in p.parts]
    for path in sorted(files, key=lambda p: p.relative_to(package_dir).as_posix()):
        relative = path.relative_to(package_dir).as_posix()
        digest.update(f"{relative}\n{text_fingerprint(path)}\n".encode("utf-8"))
    return digest.hexdigest()
