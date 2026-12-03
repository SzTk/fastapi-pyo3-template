# FastAPI + Rust (PyO3) template

A FastAPI backend whose CPU-heavy work is written in Rust and called through PyO3, built with **uv** + **maturin**, and shipped as a two-stage Docker image with no Rust toolchain in the runtime image.

The example domain is deliberately tiny (text statistics and ROT13) so the structure is easy to see and replace.

## Use as a Claude Code plugin

This repository is also a Claude Code plugin. Its skill (`skills/fastapi-pyo3/SKILL.md`) guides an agent through applying this pattern to another project, using the files here as the reference implementation.

```
/plugin marketplace add SzTk/claude-patterns
/plugin install fastapi-pyo3@claude-patterns
```

## Layout

```
backend/
├── app/
│   ├── api/routes/text.py        HTTP layer
│   ├── services/text_service.py  business rules (size limit)
│   ├── adapters/rust_core.py     the only module importing rust_core
│   └── main.py
├── rust/
│   ├── src/logic.rs              pure Rust logic (cargo test)
│   ├── src/lib.rs                PyO3 boundary
│   └── rust_core.pyi             type stub shipped in the wheel
├── tests/
├── pyproject.toml                uv project; rust-core is a path dependency
└── Dockerfile                    builder (Rust + uv) → slim runtime
```

## API

| Method | Path | Body | Response |
|---|---|---|---|
| GET | `/health` | – | `{"status": "ok"}` |
| POST | `/analyze` | multipart `file` (UTF-8 text) | `{"lines", "words", "chars", "bytes"}`; 400 if not UTF-8 |
| POST | `/rot13` | multipart `file` | ROT13 of ASCII letters, `application/octet-stream` |

Inputs over 1 MB return 413.

## Development

Requires Rust (rustup, stable) and [uv](https://docs.astral.sh/uv/).

```bash
cd backend
uv sync                      # builds the Rust extension into .venv
uv run uvicorn app.main:app --reload
uv run pytest
```

Rust only:

```bash
cd backend/rust
cargo test
```

## Docker

```bash
docker build -t fastapi-pyo3-template backend
docker run --rm -p 8000:8000 fastapi-pyo3-template
curl -F file=@README.md http://localhost:8000/analyze
```

## License

MIT-0
