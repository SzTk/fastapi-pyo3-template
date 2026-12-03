---
name: fastapi-pyo3
description: Build a FastAPI backend whose CPU-heavy work (image, text, numeric processing) is written in Rust and called through PyO3 + maturin, with a routes → services → adapters → Rust layering, uv path-dependency builds, a two-stage Docker image without the Rust toolchain, and CI. Use when the user wants to speed up Python code with Rust, embed Rust in FastAPI, or containerize a PyO3 project (e.g. 「Python の処理を Rust で速くしたい」「FastAPI に Rust を組み込みたい」「PyO3 のプロジェクトを Docker で動かしたい」).
---

# FastAPI + Rust (PyO3 + maturin) backend

The reference implementation is at `${CLAUDE_PLUGIN_ROOT}/backend`. It is a tiny example (text statistics and ROT13) in which layering, build, tests, Docker and CI are all wired together. In a new project, copy this skeleton and replace `logic.rs` and each layer's contents with the real processing.

- Last verified: 2026-12-03 (locally: cargo test 3 passed, pytest 6 passed, ruff, mypy strict; Docker image (236 MB) built, API works in the container, no `cargo` or `gcc` in the image)
- Versions: pyo3 0.28, maturin 1.x, uv 0.11, Python 3.12 (Docker) / 3.11+
- Derived from a real (private) FastAPI app that implements image filters in Rust

## When to use

Use it when:
- Some CPU-bound work is slow in Python (image processing, parsing, numerics, compression) and you want your own algorithm for it.
- You still want the API in FastAPI (Python ecosystem, ease of writing).

Do not use it when:
- NumPy, Pillow, OpenCV or another existing library is fast enough → use that first. Rust makes builds and CI heavier.
- The work is mostly I/O-bound (DB, external APIs) → Rust will not help; use async.
- The whole service can be written in Rust → Rust-only (e.g. Axum) is simpler.

## Structure and why

```
backend/
├── app/
│   ├── api/routes/text.py        HTTP layer: parse requests, map errors to status codes
│   ├── services/text_service.py  business rules (size limit); knows neither HTTP nor PyO3
│   ├── adapters/rust_core.py     the only module importing rust_core; converts pyclass → dataclass
│   └── main.py
├── rust/
│   ├── src/logic.rs   pure Rust logic, no PyO3 types → testable with cargo test
│   ├── src/lib.rs     PyO3 boundary only: type/error conversion, GIL release
│   ├── rust_core.pyi  type stub (maturin ships it in the wheel → mypy checks calls)
│   ├── Cargo.toml / pyproject.toml
├── tests/test_text.py  FastAPI → Rust end to end, no mocks
├── pyproject.toml      uv project; rust-core is a path dependency
└── Dockerfile          two stages; the runtime image has no Rust
```

- **Layering (routes → services → adapters → Rust)**: only the adapter calls Rust. When the Rust API changes there is one place to fix, and tests can swap the adapter. The adapter never hands pyclass instances upward; it returns Python dataclasses.
- **Two layers on the Rust side too (logic.rs and lib.rs)**: keeping logic free of PyO3 lets `cargo test` run without Python. lib.rs only converts and maps errors.
- **Let uv's path dependency drive the build**: `uv sync` runs maturin and installs the extension into .venv. No separate `maturin develop` step to remember. CI and Docker use the same `uv sync`.
- **Routes are `def`, not `async def`**: FastAPI runs them in a thread pool, so heavy work does not block the event loop. The Rust side also releases the GIL with `py.detach`.

## Steps

1. Inspect the target project. If it already has a FastAPI app, match its layering in `app/` and add `rust/` and an adapter to it.
2. Copy from `${CLAUDE_PLUGIN_ROOT}/backend`: `rust/`, `app/adapters/`, the relevant parts of `pyproject.toml` (the `rust-core` dependency and `[tool.uv.sources]`), `Dockerfile`, `.dockerignore`, and `${CLAUDE_PLUGIN_ROOT}/.github/workflows/ci.yml`.
3. Choose a name and replace `rust_core`. It must match in four places: `[lib] name` in `Cargo.toml`, `module-name` in `rust/pyproject.toml`, the `#[pymodule] fn` name in `lib.rs`, and the `.pyi` file name. The package name (`rust-core`) must match between the dependency and `[tool.uv.sources]` in `backend/pyproject.toml`.
4. Write the real processing in `logic.rs` and check it with `cargo test`.
5. Add `#[pyfunction]`s in `lib.rs` and update `rust_core.pyi` to match.
6. Add adapter → service → route, in that order.
7. Run `uv sync`, then `uv run pytest`, `uv run mypy`, `uv run ruff check .`; on the Rust side `cargo fmt --check` and `cargo clippy --all-targets -- -D warnings`.
8. If Docker is available, `docker build` and call the API inside the container. Otherwise rely on the CI `docker` job.

Detailed type-mapping rules (bytes, list, dict, Option, …) are in the `pyo3-type-mapping` and `pyo3-maturin` skills (SzTk/claude_python_setup).

## Pitfalls

- **Returning `Vec<u8>` gives Python a `list[int]`.** Return bytes as `Py<PyBytes>` via `PyBytes::new(py, &v).unbind()`. `test_boundary_types` checks the type.
- **Enabling `extension-module` in `Cargo.toml` makes `cargo test` fail to link.** Enable it from maturin instead (`[tool.maturin] features = ["pyo3/extension-module"]`), and set `crate-type = ["cdylib", "rlib"]`.
- **Without uv `cache-keys`, editing `.rs` files and running `uv sync` keeps the stale extension.** List `src/**/*.rs` etc. under `[tool.uv] cache-keys` in `rust/pyproject.toml` (confirmed 2026-12-03: removing them stops rebuilds).
- **Do not name a Rust module `core`.** It clashes with the built-in `core` crate. The reference uses `logic`.
- **Since pyo3 0.26, the GIL-release function is `py.detach`, not `allow_threads`.** Code from older articles will not compile as-is.
- **Both Docker stages must use the same Python image.** The venv's python is a symlink to the base image's python, and the extension is built for `cpython-312`. Set `UV_PYTHON_DOWNLOADS=never` so uv does not fetch a different Python.
- **Exclude `.venv/` and `rust/target/` in `.dockerignore`.** A host-built .so leaking in breaks imports in the container or bloats the image.
- **The `.pyi` is synced by hand.** When a Rust function changes, update `rust_core.pyi` too; mypy strict catches mismatches.
- **Validate types and values in the service before calling Rust.** PyO3 raises `TypeError` for wrong argument types and `OverflowError` for e.g. a negative number into `u32`; unless caught in the route they become 500. The original project converted JSON values with `int()`/`float()` in the service and raised `ValueError` (→ 400) for missing values.

## Verify

- `cargo test`, `uv run pytest`, `uv run mypy` pass.
- The Docker image contains no `cargo` (the CI smoke test checks this).
- Invalid input to the API returns 400 or 413, not 500.

## After applying

If anything did not work as the reference or these steps describe, tell the user and propose adding it to the Pitfalls section of this SKILL.md or to the code in this template's repository (https://github.com/SzTk/fastapi-pyo3-template). When it is applied, bump `version` in `.claude-plugin/plugin.json`.
