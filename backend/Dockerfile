# ── Stage 1: build the venv (Rust toolchain lives only here) ────────────────
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.11.2 /uv /usr/local/bin/uv

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
       | sh -s -- -y --profile minimal --default-toolchain stable
ENV PATH="/root/.cargo/bin:${PATH}" \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app
# Dependencies first (incl. the Rust extension) so app-code edits reuse this layer.
COPY pyproject.toml uv.lock ./
COPY rust/ ./rust/
RUN uv sync --frozen --no-dev

COPY app/ ./app/

# ── Stage 2: runtime (no Rust, no compiler) ─────────────────────────────────
# Must be the SAME Python image as the builder: the venv's python symlink and the
# compiled extension (cpython-312) depend on it.
FROM python:3.12-slim

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/app /app/app
ENV PATH="/app/.venv/bin:${PATH}"

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
