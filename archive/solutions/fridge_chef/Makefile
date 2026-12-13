.DEFAULT_GOAL := help
.PHONY: help install format lint test check run-ui evaluate docker-build docker-up docker-down ci

help:  ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-13s %s\n", $$1, $$2}'

install:  ## Create .venv from uv.lock and set up git hooks
	uv sync
	uv run pre-commit install

format:  ## Rewrite code into the standard style
	uv run ruff format .
	uv run ruff check --fix .

lint:  ## Check style and common bugs
	uv run ruff format --check .
	uv run ruff check .

test:  ## Run the tests (no API key needed)
	uv run pytest

check: lint test  ## Everything CI checks

run-ui:  ## Streamlit UI at http://localhost:8501
	uv run streamlit run streamlit_app.py

evaluate:  ## Precision and recall on eval_photos/ (calls the real model)
	uv run python evaluate.py

docker-build:  ## Build the container image
	docker build -t fridge-chef .

docker-up:  ## Run the UI in a container
	docker compose up --build

docker-down:  ## Stop it
	docker compose down

ci:  ## What GitHub Actions runs
	uv sync --locked
	$(MAKE) check
