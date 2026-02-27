"""Tests for CommitmentService."""

from datetime import datetime
from unittest.mock import patch

import pytest

from commitctl.domain.enums import Status
from commitctl.services import CommitmentService
from commitctl.services.lifecycle import LifecycleError


@pytest.fixture
def fixed_now() -> datetime:
    """Fixed reference time for tests."""
    return datetime(2025, 2, 27, 10, 0, 0)


def test_take_creates_planned(service: CommitmentService, fixed_now: datetime) -> None:
    """take() creates commitment with status PLANNED."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        c = service.take("API endpoint", 3.0, "today")
    assert c.status == Status.PLANNED
    assert c.title == "API endpoint"
    assert c.estimate_hours == 3.0
    assert c.taken_at == fixed_now


def test_start_lifecycle(service: CommitmentService, fixed_now: datetime) -> None:
    """start() transitions planned -> started."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        c = service.take("Task", 1.0, "today")
    c2 = service.start(c.id)
    assert c2.status == Status.STARTED
    assert c2.started_at is not None


def test_done_lifecycle(service: CommitmentService, fixed_now: datetime) -> None:
    """done() transitions started -> done."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        c = service.take("Task", 1.0, "today")
    service.start(c.id)
    c3 = service.done(c.id)
    assert c3.status == Status.DONE
    assert c3.completed_at is not None


def test_start_twice_raises(service: CommitmentService, fixed_now: datetime) -> None:
    """Repeated start raises LifecycleError."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        c = service.take("Task", 1.0, "today")
    service.start(c.id)
    with pytest.raises(LifecycleError):
        service.start(c.id)


def test_done_without_start_raises(
    service: CommitmentService, fixed_now: datetime
) -> None:
    """done() on planned commitment raises LifecycleError."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        c = service.take("Task", 1.0, "today")
    with pytest.raises(LifecycleError):
        service.done(c.id)


def test_list_active(service: CommitmentService, fixed_now: datetime) -> None:
    """list_active returns non-expired commitments."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        service.take("A", 1.0, "today")
        service.take("B", 2.0, "tomorrow")
    items = service.list_active()
    assert len(items) == 2


def test_expire_overdue_returns_count(
    service: CommitmentService, fixed_now: datetime
) -> None:
    """expire_overdue returns count of expired items."""
    with patch("commitctl.services.commitment_service.now", return_value=fixed_now):
        service.take("Overdue", 1.0, "2025-02-26")
    now_past = datetime(2025, 2, 27, 12, 0, 0)
    with patch("commitctl.services.commitment_service.now", return_value=now_past):
        count = service.expire_overdue()
    assert count == 1
    items = service.list_active()
    assert len(items) == 0
