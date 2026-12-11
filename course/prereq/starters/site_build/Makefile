# make install / check / build / serve.  `make` alone lists the targets. Windows: run inside WSL.
.DEFAULT_GOAL := help
.PHONY: help install format lint test check build serve ci clean

# T5: GitHub Pages serves /docs from main. T7: change to _site and let Actions deploy it.
SITE_DIR ?= docs

help:  ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-9s %s\n", $$1, $$2}'

install:  ## Create .venv and install exact versions from uv.lock
	uv sync

format:  ## Rewrite code into the standard style
	uv run ruff format .
	uv run ruff check --fix .

lint:  ## Check style without changing files
	uv run ruff format --check .
	uv run ruff check .

test:  ## Run the tests
	uv run pytest

check: lint test  ## Everything CI checks

build:  ## Render projects.yaml into $(SITE_DIR)/
	uv run python build.py $(SITE_DIR)

serve: build  ## Build, then preview at http://localhost:8000
	uv run python -m http.server 8000 --directory $(SITE_DIR)

ci:  ## What GitHub Actions runs
	uv sync --locked
	$(MAKE) check

clean:  ## Delete caches
	rm -rf .pytest_cache .ruff_cache _site
