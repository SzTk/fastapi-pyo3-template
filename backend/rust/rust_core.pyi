# Type stub for the rust_core extension. maturin ships it in the wheel with py.typed,
# so mypy checks calls into Rust. Keep it in sync with src/lib.rs.

class TextStats:
    @property
    def lines(self) -> int: ...
    @property
    def words(self) -> int: ...
    @property
    def chars(self) -> int: ...
    @property
    def bytes(self) -> int: ...

def analyze_text(data: bytes) -> TextStats:
    """Raises ValueError if data is not valid UTF-8."""

def rot13(data: bytes) -> bytes: ...
