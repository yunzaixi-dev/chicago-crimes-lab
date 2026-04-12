FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /workspace

COPY pyproject.toml ./
COPY src ./src
COPY scripts ./scripts

RUN uv sync --no-dev

CMD ["uv", "run", "python", "scripts/run_api.py"]
