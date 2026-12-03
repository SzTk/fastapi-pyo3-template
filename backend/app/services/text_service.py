"""Business rules. Calls adapters only; knows nothing about HTTP or PyO3."""

from app.adapters import rust_core
from app.adapters.rust_core import TextStats

MAX_INPUT_BYTES = 1_000_000


class InputTooLargeError(ValueError):
    pass


def _check_size(data: bytes) -> None:
    if len(data) > MAX_INPUT_BYTES:
        raise InputTooLargeError(
            f"input is {len(data)} bytes; the limit is {MAX_INPUT_BYTES}"
        )


def analyze(data: bytes) -> TextStats:
    _check_size(data)
    return rust_core.analyze_text(data)


def rot13(data: bytes) -> bytes:
    _check_size(data)
    return rust_core.rot13(data)
