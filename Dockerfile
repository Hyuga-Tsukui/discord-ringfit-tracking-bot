# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
ENV UV_PYTHON_INSTALL_DIR=/python
ENV UV_PYTHON_PREFERENCE=only-managed

RUN uv python install 3.12

WORKDIR /app

# 依存ファイルを先にコピーして sync（キャッシュ用）
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev --no-editable

# アプリ本体をコピーして project install
COPY . .
RUN uv sync --frozen --no-dev --no-editable

FROM gcr.io/distroless/cc
WORKDIR /app

COPY --from=builder /python /python
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:/python/bin:${PATH}"
ENV PYTHONUNBUFFERED=1

CMD ["/app/.venv/bin/python", "/app/bot.py"]
