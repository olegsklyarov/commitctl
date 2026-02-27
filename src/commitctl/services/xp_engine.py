"""XP (experience points) calculation and award rules."""

from datetime import datetime

from commitctl.domain.models import Commitment

START_LATENCY_THRESHOLD_MINUTES = 30
OVERRUN_TOLERANCE = 1.3  # actual_time <= estimate * 1.3
XP_START_FIRST = 2
XP_START_NORMAL = 1
XP_DONE_EARLY = 3
XP_DAILY_BONUS = 5
ACCURACY_THRESHOLD = 0.8


def _minutes_between(start: datetime, end: datetime) -> float:
    """Minutes between two datetimes."""
    delta = end - start
    return delta.total_seconds() / 60


def _actual_hours(c: Commitment) -> float:
    """Actual work hours from started_at to completed_at."""
    if c.started_at is None or c.completed_at is None:
        return 0.0
    return _minutes_between(c.started_at, c.completed_at) / 60


def _is_on_time(c: Commitment) -> bool:
    """Completed before deadline and within overrun tolerance."""
    if c.started_at is None or c.completed_at is None:
        return False
    if c.completed_at > c.deadline:
        return False
    actual = _actual_hours(c)
    return actual <= c.estimate_hours * OVERRUN_TOLERANCE


def calculate_start_xp(
    commitment: Commitment,
    started_at: datetime,
    is_first_start_today: bool,
) -> int:
    """
    XP for start action.
    +2 if start <= 30 min after taken_at AND first start of day.
    +1 for normal (sequential) start.
    """
    latency_min = _minutes_between(commitment.taken_at, started_at)
    if is_first_start_today and latency_min <= START_LATENCY_THRESHOLD_MINUTES:
        return XP_START_FIRST
    return XP_START_NORMAL


def calculate_done_xp(commitment: Commitment) -> int:
    """
    XP for done action.
    +3 if early completion (actual <= estimate*1.3, before deadline).
    +0 if overrun or late.
    """
    if not _is_on_time(commitment):
        return 0
    return XP_DONE_EARLY


def calculate_accuracy(done_commitments: list[Commitment]) -> float:
    """
    Accuracy = on_time_count / done_count.
    Returns 0 if no done commitments.
    """
    if not done_commitments:
        return 0.0
    on_time = sum(1 for c in done_commitments if _is_on_time(c))
    return on_time / len(done_commitments)


def should_award_daily_bonus(accuracy: float) -> bool:
    """Daily bonus when accuracy > 0.8."""
    return accuracy > ACCURACY_THRESHOLD
