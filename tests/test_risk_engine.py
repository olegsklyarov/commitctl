"""Tests for risk engine."""

from datetime import datetime

from commitctl.domain.enums import Status
from commitctl.domain.models import Commitment
from commitctl.services.risk_engine import (
    calculate_daily_risk,
    planned_hours_today,
    remaining_hours,
)


def _commitment(
    id: int,
    deadline: datetime,
    estimate_hours: float,
    status: Status,
) -> Commitment:
    return Commitment(
        id=id,
        title="Test",
        deliverable="Test",
        estimate_hours=estimate_hours,
        deadline=deadline,
        taken_at=deadline,
        started_at=None,
        completed_at=None,
        status=status,
    )


def test_remaining_hours_empty() -> None:
    """remaining_hours returns 0 for empty list."""
    assert remaining_hours([], reference=datetime(2025, 2, 27)) == 0.0


def test_remaining_hours_sum_planned_and_started() -> None:
    """remaining_hours sums estimate for planned and started due today."""
    ref = datetime(2025, 2, 27, 12, 0)
    items = [
        _commitment(1, datetime(2025, 2, 27, 18, 0), 2.0, Status.PLANNED),
        _commitment(2, datetime(2025, 2, 27, 20, 0), 3.0, Status.STARTED),
        _commitment(3, datetime(2025, 2, 28, 18, 0), 1.0, Status.PLANNED),
    ]
    assert remaining_hours(items, reference=ref) == 5.0


def test_remaining_hours_ignores_done() -> None:
    """remaining_hours ignores DONE commitments."""
    ref = datetime(2025, 2, 27, 12, 0)
    items = [
        _commitment(1, datetime(2025, 2, 27, 18, 0), 2.0, Status.DONE),
    ]
    assert remaining_hours(items, reference=ref) == 0.0


def test_planned_hours_today() -> None:
    """planned_hours_today sums estimate for today, planned or started."""
    ref = datetime(2025, 2, 27, 12, 0)
    items = [
        _commitment(1, datetime(2025, 2, 27, 18, 0), 2.0, Status.PLANNED),
        _commitment(2, datetime(2025, 2, 27, 20, 0), 2.0, Status.STARTED),
    ]
    assert planned_hours_today(items, reference=ref) == 4.0


def test_calculate_daily_risk_low() -> None:
    """LOW when ratio < 0.6."""
    assert calculate_daily_risk(3.0, 8.0) == "LOW"
    assert calculate_daily_risk(4.0, 10.0) == "LOW"


def test_calculate_daily_risk_medium() -> None:
    """MEDIUM when 0.6 <= ratio <= 1.0."""
    assert calculate_daily_risk(5.0, 8.0) == "MEDIUM"
    assert calculate_daily_risk(8.0, 8.0) == "MEDIUM"


def test_calculate_daily_risk_high() -> None:
    """HIGH when ratio > 1.0."""
    assert calculate_daily_risk(9.0, 8.0) == "HIGH"
    assert calculate_daily_risk(10.0, 8.0) == "HIGH"


def test_calculate_daily_risk_default_hours() -> None:
    """Uses AVAILABLE_WORK_HOURS when not specified."""
    risk = calculate_daily_risk(8.0)
    assert risk == "MEDIUM"
