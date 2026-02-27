"""Tests for lifecycle validation."""

import pytest

from commitctl.domain.enums import Status
from commitctl.domain.models import Commitment
from commitctl.services.lifecycle import (
    LifecycleError,
    validate_completion,
    validate_start,
)


def _commitment(status: Status) -> Commitment:
    from datetime import datetime

    return Commitment(
        id=1,
        title="Test",
        deliverable="Test",
        estimate_hours=1.0,
        deadline=datetime(2025, 2, 28),
        taken_at=datetime(2025, 2, 27),
        started_at=None,
        completed_at=None,
        status=status,
    )


def test_validate_start_planned_ok() -> None:
    """validate_start passes for PLANNED."""
    c = _commitment(Status.PLANNED)
    validate_start(c)


def test_validate_start_started_raises() -> None:
    """validate_start raises for STARTED."""
    c = _commitment(Status.STARTED)
    with pytest.raises(LifecycleError, match="must be planned"):
        validate_start(c)


def test_validate_start_done_raises() -> None:
    """validate_start raises for DONE."""
    c = _commitment(Status.DONE)
    with pytest.raises(LifecycleError, match="must be planned"):
        validate_start(c)


def test_validate_completion_started_ok() -> None:
    """validate_completion passes for STARTED."""
    c = _commitment(Status.STARTED)
    validate_completion(c)


def test_validate_completion_planned_raises() -> None:
    """validate_completion raises for PLANNED."""
    c = _commitment(Status.PLANNED)
    with pytest.raises(LifecycleError, match="must be started"):
        validate_completion(c)


def test_validate_completion_done_raises() -> None:
    """validate_completion raises for DONE."""
    c = _commitment(Status.DONE)
    with pytest.raises(LifecycleError, match="must be started"):
        validate_completion(c)
