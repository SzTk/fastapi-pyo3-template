"""Adapter for the rust_core PyO3 extension.

This is the only module that imports `rust_core`. Services call these functions,
so the rest of the app does not depend on the extension's raw API, and a pure-Python
fallback or a mock can be swapped in here.
"""

from dataclasses import dataclass

import rust_core


@dataclass(frozen=True)
class TextStats:
    lines: int
    words: int
    chars: int
    bytes: int


def analyze_text(data: bytes) -> TextStats:
    """Raises ValueError if data is not valid UTF-8."""
    s = rust_core.analyze_text(data)
    # Convert the pyclass to a plain dataclass so upper layers never hold Rust objects.
    return TextStats(lines=s.lines, words=s.words, chars=s.chars, bytes=s.bytes)


def rot13(data: bytes) -> bytes:
    return rust_core.rot13(data)
