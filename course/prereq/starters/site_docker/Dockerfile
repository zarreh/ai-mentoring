# Multi-stage build: stage 1 has Python and builds the page; stage 2 only serves files.
# The final image contains no Python, no uv and no source code: smaller and less to attack.

# ---- stage 1: build ----
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /bin/
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY build.py projects.yaml ./
COPY templates ./templates
COPY static ./static
RUN uv run --no-dev python build.py /out

# ---- stage 2: serve ----
FROM nginx:1.30-alpine
COPY --from=build /out /usr/share/nginx/html
EXPOSE 80
