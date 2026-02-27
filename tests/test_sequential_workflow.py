"""
Sequential 3 Commitments, On-Time Execution.

Scenario: User plans 3 commitments, starts within 30 min, completes all before deadline.
No overcommit. No late start. No deadline violation.
"""

from datetime import datetime

import pytest

from commitctl.domain.enums import Status
from commitctl.services import CommitmentService
from commitctl.services.risk_engine import calculate_daily_risk, remaining_hours
from commitctl.utils.time import reset_now_provider, set_now_provider

# Timeline: 2026-02-27, DATE from test case
T_08_55 = datetime(2026, 2, 27, 8, 55, 0)
T_09_10 = datetime(2026, 2, 27, 9, 10, 0)
T_11_40 = datetime(2026, 2, 27, 11, 40, 0)
T_11_45 = datetime(2026, 2, 27, 11, 45, 0)
T_12_45 = datetime(2026, 2, 27, 12, 45, 0)
T_15_00 = datetime(2026, 2, 27, 15, 0, 0)
T_16_00 = datetime(2026, 2, 27, 16, 0, 0)


@pytest.fixture(autouse=True)
def reset_time() -> None:
    """Reset now provider after each test."""
    yield
    reset_now_provider()


def test_sequential_three_commitments_on_time(
    service: CommitmentService,
) -> None:
    """
    Full scenario: 3 commitments, sequential start/done, no expired.
    Verifies: no auto-expire, no overcommit penalty, all complete before deadline.
    """
    # Step 1 — CREATE (08:55)
    set_now_provider(lambda: T_08_55)
    c1 = service.take("API streaming endpoint", 3.0, "today")
    c2 = service.take("Fix auth refresh bug", 1.0, "today")
    c3 = service.take("Logs cleanup batch", 1.0, "today")

    assert c1.status == Status.PLANNED
    assert c2.status == Status.PLANNED
    assert c3.status == Status.PLANNED

    today_items = service.list_today()
    assert len(today_items) == 3
    total_hours = sum(c.estimate_hours for c in today_items)
    assert total_hours == 5.0

    rem = remaining_hours(today_items, reference=T_08_55)
    assert rem == 5.0
    risk = calculate_daily_risk(rem)
    assert risk in ("LOW", "MEDIUM")  # 5/8=0.625 → MEDIUM

    # Step 2 — START #1 (09:10)
    set_now_provider(lambda: T_09_10)
    c1 = service.start(1)
    assert c1.status == Status.STARTED
    assert c1.started_at == T_09_10

    # Step 3 — DONE #1 (11:40)
    set_now_provider(lambda: T_11_40)
    c1 = service.done(1)
    assert c1.status == Status.DONE
    assert c1.completed_at == T_11_40

    # Step 4 — START #2 (11:45)
    set_now_provider(lambda: T_11_45)
    c2 = service.start(2)
    assert c2.status == Status.STARTED

    # Step 5 — DONE #2 (12:45)
    set_now_provider(lambda: T_12_45)
    c2 = service.done(2)
    assert c2.status == Status.DONE

    # Step 6 — START #3 (15:00)
    set_now_provider(lambda: T_15_00)
    c3 = service.start(3)
    assert c3.status == Status.STARTED

    # Step 7 — DONE #3 (16:00)
    set_now_provider(lambda: T_16_00)
    c3 = service.done(3)
    assert c3.status == Status.DONE

    # Step 8 — END OF DAY: no auto-expire, all done, daily bonus
    set_now_provider(lambda: T_16_00)
    expired_count = service.expire_overdue()
    assert expired_count == 0
    service.maybe_award_daily_bonus()

    active = service.list_active()
    assert len(active) == 3
    done_count = sum(1 for c in active if c.status == Status.DONE)
    assert done_count == 3

    # All completed before deadline (23:59:59 same day)
    for c in active:
        assert c.deadline >= T_16_00
        assert c.status != Status.EXPIRED

    # XP: 2 (first start) + 3 (done) + 1 + 3 + 1 + 3 (sequential) + 5 (daily) = 18
    total_xp = service.get_total_xp()
    assert total_xp == 18


def test_overcommit_risk_detected() -> None:
    """
    Overcommit: > 60% day capacity should yield MEDIUM or HIGH risk.
    5h / 8h = 0.625 → MEDIUM.
    """
    rem = 5.0
    risk = calculate_daily_risk(rem)
    assert risk == "MEDIUM"

    rem_high = 9.0
    risk_high = calculate_daily_risk(rem_high)
    assert risk_high == "HIGH"


def test_sequential_starts_not_expired(
    service: CommitmentService,
) -> None:
    """
    Commitments not auto-expired when workflow is sequential.
    Even if expire_overdue runs during the day, nothing expires.
    """
    set_now_provider(lambda: T_08_55)
    service.take("Task 1", 2.0, "today")
    service.take("Task 2", 2.0, "today")

    set_now_provider(lambda: T_09_10)
    service.start(1)

    # Run expire at midday - deadlines are 23:59, so none overdue
    set_now_provider(lambda: datetime(2026, 2, 27, 12, 0, 0))
    count = service.expire_overdue()
    assert count == 0

    active = service.list_active()
    assert len(active) == 2
    assert all(c.status != Status.EXPIRED for c in active)
