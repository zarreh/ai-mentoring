# The project's front door: every common task is one `make <target>`.
# You, a teammate and CI all run the same commands. `make` alone lists the targets.
# Windows: run make inside WSL.

.DEFAULT_GOAL := help
.PHONY: help install format lint test check run-api run-ui run-cli docker-build docker-up docker-down ci clean

IMAGE := incident-extractor

help:  ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-13s %s\n", $$1, $$2}'

install:  ## Create .venv, install the app + dev tools from uv.lock, set up git hooks
	uv sync
	uv run pre-commit install

format:  ## Rewrite code into the standard style
	uv run ruff format .
	uv run ruff check --fix .

lint:  ## Check style and common bugs without changing files
	uv run ruff format --check .
	uv run ruff check .

test:  ## Run the tests (no API key needed)
	uv run pytest

check: lint test  ## Everything CI checks, locally

run-api:  ## API with auto-reload at http://127.0.0.1:8000/docs
	uv run fastapi dev src/incident_extractor/api.py

run-ui:  ## Streamlit UI at http://localhost:8501
	uv run streamlit run streamlit_app.py

run-cli:  ## Extract one note from the command line
	echo "Line 2 conveyor stopped twice tonight, sensor fault suspected, no injuries." | uv run incident-extract

docker-build:  ## Build the container image
	docker build -t $(IMAGE) .

docker-up:  ## Run API (port 8000) and UI (port 8501) in containers
	docker compose up --build

docker-down:  ## Stop the containers
	docker compose down

ci:  ## What GitHub Actions runs: exact versions from uv.lock, then all checks
	uv sync --locked
	$(MAKE) check

clean:  ## Delete caches and build output
	rm -rf .pytest_cache .ruff_cache dist
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
