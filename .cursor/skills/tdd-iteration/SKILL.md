---
name: tdd-iteration
description: Guides TDD (Test-Driven Development) iteration: write stub → write test → red → implement → green → full suite green. Use when implementing features with TDD, when the user asks for TDD approach, or when iterating on new code.
---

# TDD Iteration

Follow this workflow for each feature or function. Do not skip steps.

## Iteration Steps

```
1. Stub     → Write function stub (signature + pass/raise NotImplementedError)
2. Test     → Write test that exercises the expected behavior
3. Red      → Run test — it must FAIL (proves test is not vacuous)
4. Implement→ Implement the stub to satisfy the test
5. Green    → Run test — it must PASS
6. Suite    → Run full test suite (make pytest) — all tests must pass
```

## Stub

Create minimal implementation: correct signature and either `pass` or `raise NotImplementedError`. No logic yet.

```python
def calculate_risk(commitments: list[Commitment]) -> float:
    raise NotImplementedError
```

## Test

Write a test that defines desired behavior. Run only the new test first (`pytest path/to/test_file.py::test_name -v`).

## Red

Test must fail. If it passes before implementation, the test is useless (e.g. asserts nothing or duplicates existing behavior).

## Implement

Implement only what the test requires. Do not over-engineer.

## Green

The new test passes. Single test run: `pytest path/to/test_file.py::test_name -v`.

## Full Suite

Run all tests before moving on:

```bash
make pytest
```

If any test fails, fix before proceeding. After passing, run `make check` for full quality gate (see [quality-tools](../quality-tools/SKILL.md)).

## Checklist

- [ ] Stub written
- [ ] Test written
- [ ] Test fails (red)
- [ ] Implementation complete
- [ ] Test passes (green)
- [ ] `make pytest` passes
- [ ] `make check` passes (optional, before commit)
