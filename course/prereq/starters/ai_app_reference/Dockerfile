# One image runs either the API (default) or the UI (see compose.yaml).
FROM python:3.12-slim

# uv, copied from its official image at a pinned version
COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# 1. Dependencies first: this layer is cached and only rebuilt when pyproject.toml or uv.lock change.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# 2. Then the code, which changes often.
COPY README.md streamlit_app.py ./
COPY src ./src
RUN uv sync --locked --no-dev

ENV PATH="/app/.venv/bin:$PATH"

# Do not run as root inside the container.
RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["fastapi", "run", "src/incident_extractor/api.py", "--port", "8000"]
