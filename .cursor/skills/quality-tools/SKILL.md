---
name: quality-tools
description: Runs and applies Python quality checks (isort, ruff format, ruff lint, mypy, pytest). Use when checking code quality, fixing lint issues, running tests, or when the user asks about quality tools, formatting, type checking, or tests.
---

# Quality Tools

The project uses automated quality tools. All tools are installed via `uv` (see uv-package-management rule).

## Tools

| Tool | Purpose |
|------|---------|
| isort | Import sorting |
| ruff format | Code formatting |
| ruff check | Linting |
| mypy | Type checking |
| pytest | Unit tests |

## Makefile Commands

**Check mode** (read-only, fails on issues):

```bash
make check          # All checks
make isort          # Import order only
make ruff-format    # Format check only
make ruff-lint      # Lint check only
make mypy           # Type check only
make pytest         # Run tests only
```

**Fix mode** (modifies files):

```bash
make fix            # isort + ruff format + ruff fix
make isort-fix      # Fix imports
make ruff-format-fix # Format code
make ruff-fix       # Auto-fix lint issues
```

After `make fix`, run `make mypy` to verify types (mypy has no auto-fix).

## CI

GitHub Actions runs `make check` equivalent on every push/PR via `.github/workflows/quality.yml`.
