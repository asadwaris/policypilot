.PHONY: setup lint format test check download parse

setup:          ## install deps + git hooks
	uv sync
	uv run pre-commit install

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest --cov=policypilot --cov-report=term-missing

check: lint test

download:       ## fetch official texts into data/raw/
	uv run policypilot download

parse:          ## build data/processed/units.jsonl + quality checks
	uv run policypilot parse
