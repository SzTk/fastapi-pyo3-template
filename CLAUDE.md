# CLAUDE.md

This repository is both:

1. **A reference implementation** of a FastAPI backend with a Rust (PyO3 + maturin) extension, built with uv and a two-stage Docker image (`backend/`), and
2. **A Claude Code plugin** (`fastapi-pyo3`) whose skill tells an agent how to apply that pattern to another project. It is listed in the `SzTk/claude-patterns` marketplace.

How to *apply* the pattern lives in `skills/fastapi-pyo3/SKILL.md`, not here. This file is about maintaining the repository itself.

## Layering (keep it)

- `app/api/routes/` → `app/services/` → `app/adapters/` → `rust_core`
- Only `app/adapters/rust_core.py` imports `rust_core`.
- Rust: `src/logic.rs` (pure Rust, no PyO3) and `src/lib.rs` (PyO3 boundary only).

## Rules when changing this repo

- **Keep SKILL.md and the code in sync in the same commit** (file layout, names, pitfalls).
- **Keep `backend/rust/rust_core.pyi` in sync with `src/lib.rs`.**
- **Bump `version` in `.claude-plugin/plugin.json`** on every change meant to reach other environments. Do not put `version` in the marketplace entry.
- **Update the "Last verified" line in SKILL.md** when you re-verify, with the date and what was verified.

## Checks

```bash
cd backend/rust && cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test
```

```bash
cd backend && uv sync && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest
```

```bash
claude plugin validate .
```

Docker is verified by the `docker` job in `.github/workflows/ci.yml` (also runs weekly).
