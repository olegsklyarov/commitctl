.PHONY: check fix isort ruff-format ruff-lint mypy pytest

# Run all checks (no modifications)
check: isort ruff-format ruff-lint mypy pytest

# Run all fixes (modifies files)
fix: isort-fix ruff-format-fix ruff-fix
	@echo "Fix complete. Run 'make mypy' to verify types."

# Individual checks
isort:
	uv run isort --check-only src tests

ruff-format:
	uv run ruff format --check src tests

ruff-lint:
	uv run ruff check src tests

mypy:
	uv run mypy src

pytest:
	uv run pytest

# Individual fixes
isort-fix:
	uv run isort src tests

ruff-format-fix:
	uv run ruff format src tests

ruff-fix:
	uv run ruff check --fix src tests
