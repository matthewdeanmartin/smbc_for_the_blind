.PHONY: help install test check web-gen web-serve web-css

help:
	@echo "make web-gen     Build the site in blind_smbc/dist"
	@echo "make web-serve   Build and serve at http://localhost:8080"
	@echo "make web-css     Rebuild styles with Node"
	@echo "make check       Run lint, type checks and tests"

install:
	uv sync --locked

test:
	uv run --locked pytest

check:
	uv run --locked ruff check .
	uv run --locked mypy blind_smbc test
	uv run --locked pytest

web-gen:
	uv run --locked --no-dev python -m blind_smbc.generator

web-serve: web-gen
	uv run --locked --no-dev python -m http.server 8080 --bind 127.0.0.1 --directory blind_smbc/dist

web-css:
	cd blind_smbc/uswds && npm ci --ignore-scripts && npm run build
