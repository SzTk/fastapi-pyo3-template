"""End-to-end tests through FastAPI -> service -> adapter -> Rust. No mocks."""

import rust_core
from fastapi.testclient import TestClient

from app.adapters import rust_core as adapter
from app.services.text_service import MAX_INPUT_BYTES


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_analyze(client: TestClient) -> None:
    text = "hello world\nこんにちは".encode()
    r = client.post("/analyze", files={"file": ("a.txt", text)})
    assert r.status_code == 200
    assert r.json() == {"lines": 2, "words": 3, "chars": 17, "bytes": 27}


def test_analyze_invalid_utf8_is_400(client: TestClient) -> None:
    r = client.post("/analyze", files={"file": ("a.bin", b"\xff\xfe")})
    assert r.status_code == 400
    assert "UTF-8" in r.json()["detail"]["message"]


def test_too_large_is_413(client: TestClient) -> None:
    r = client.post("/rot13", files={"file": ("a.txt", b"a" * (MAX_INPUT_BYTES + 1))})
    assert r.status_code == 413


def test_rot13_roundtrip(client: TestClient) -> None:
    data = b"Hello, World! \xff\x00"
    r = client.post("/rot13", files={"file": ("a.bin", data)})
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/octet-stream"
    back = client.post("/rot13", files={"file": ("b.bin", r.content)})
    assert back.content == data


def test_boundary_types() -> None:
    # Guards against returning Vec<u8> (which Python sees as list[int]).
    assert isinstance(rust_core.rot13(b"abc"), bytes)
    # The adapter hands upper layers plain Python objects, not pyclass instances.
    assert isinstance(adapter.analyze_text(b"a b"), adapter.TextStats)
