FROM ghcr.io/astral-sh/uv:0.5.18-python3.11-bookworm AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_SYSTEM_PYTHON=1

COPY pyproject.toml README.md ./
RUN uv pip install ".[dev]"

COPY agents ./agents
COPY api ./api
COPY graph ./graph
COPY mcp_servers ./mcp_servers
COPY schemas ./schemas
COPY services ./services
COPY docs ./docs
COPY tests ./tests

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
