"""Tests for XP engine."""

from datetime import datetime

from commitctl.domain.enums import Status
from commitctl.domain.models import Commitment
from commitctl.services.xp_engine import (
    calculate_accuracy,
    calculate_done_xp,
    calculate_start_xp,
    should_award_daily_bonus,
)


def _commitment(
    id: int,
    estimate_hours: float,
    taken_at: datetime,
    started_at: datetime | None,
    completed_at: datetime | None,
    deadline: datetime,
    status: Status = Status.DONE,
) -> Commitment:
    return Commitment(
        id=id,
        title="Test",
        deliverable="Test",
        estimate_hours=estimate_hours,
        deadline=deadline,
        taken_at=taken_at,
        started_at=started_at,
        completed_at=completed_at,
        status=status,
    )


def test_start_xp_first_of_day_under_30min() -> None:
    """+2 XP for first start within 30 min."""
    taken = datetime(2026, 2, 27, 8, 55)
    started = datetime(2026, 2, 27, 9, 10)  # 15 min
    c = _commitment(1, 1.0, taken, started, None, datetime(2026, 2, 27, 23, 59))
    xp = calculate_start_xp(c, started, is_first_start_today=True)
    assert xp == 2


def test_start_xp_first_of_day_over_30min() -> None:
    """+1 XP when first but > 30 min latency."""
    taken = datetime(2026, 2, 27, 8, 55)
    started = datetime(2026, 2, 27, 9, 30)  # 35 min
    c = _commitment(1, 1.0, taken, started, None, datetime(2026, 2, 27, 23, 59))
    xp = calculate_start_xp(c, started, is_first_start_today=True)
    assert xp == 1


def test_start_xp_sequential() -> None:
    """+1 XP for sequential (not first) start."""
    taken = datetime(2026, 2, 27, 8, 55)
    started = datetime(2026, 2, 27, 11, 45)
    c = _commitment(1, 1.0, taken, started, None, datetime(2026, 2, 27, 23, 59))
    xp = calculate_start_xp(c, started, is_first_start_today=False)
    assert xp == 1


def test_done_xp_early_completion() -> None:
    """+3 XP when actual <= estimate*1.3 and before deadline."""
    started = datetime(2026, 2, 27, 9, 10)
    completed = datetime(2026, 2, 27, 11, 40)  # 2.5h for 3h estimate
    deadline = datetime(2026, 2, 27, 23, 59)
    c = _commitment(1, 3.0, datetime(2026, 2, 27, 8, 55), started, completed, deadline)
    xp = calculate_done_xp(c)
    assert xp == 3


def test_done_xp_overrun_no_xp() -> None:
    """0 XP when actual > estimate*1.3."""
    started = datetime(2026, 2, 27, 9, 0)
    completed = datetime(2026, 2, 27, 13, 0)  # 4h for 2h estimate (2.0 > 1.3)
    deadline = datetime(2026, 2, 27, 23, 59)
    c = _commitment(1, 2.0, datetime(2026, 2, 27, 8, 55), started, completed, deadline)
    xp = calculate_done_xp(c)
    assert xp == 0


def test_done_xp_late_no_xp() -> None:
    """0 XP when completed after deadline."""
    started = datetime(2026, 2, 27, 9, 0)
    completed = datetime(2026, 2, 28, 0, 10)  # past midnight
    deadline = datetime(2026, 2, 27, 23, 59)
    c = _commitment(1, 1.0, datetime(2026, 2, 27, 8, 55), started, completed, deadline)
    xp = calculate_done_xp(c)
    assert xp == 0


def test_accuracy_all_on_time() -> None:
    """Accuracy 1.0 when all completed on time."""
    items = [
        _commitment(
            1,
            2.0,
            datetime(2026, 2, 27, 8, 0),
            datetime(2026, 2, 27, 9, 0),
            datetime(2026, 2, 27, 11, 0),
            datetime(2026, 2, 27, 23, 59),
        ),
    ]
    assert calculate_accuracy(items) == 1.0


def test_accuracy_empty() -> None:
    """Accuracy 0 when no commitments."""
    assert calculate_accuracy([]) == 0.0


def test_should_award_daily_bonus() -> None:
    """Daily bonus when accuracy > 0.8."""
    assert should_award_daily_bonus(0.81) is True
    assert should_award_daily_bonus(0.8) is False
    assert should_award_daily_bonus(0.79) is False
