"""Risk calculation for daily overload detection."""

from datetime import datetime

from commitctl.domain.enums import Status
from commitctl.domain.models import Commitment
from commitctl.utils.time import now

AVAILABLE_WORK_HOURS = 8.0


def planned_hours_today(
    commitments: list[Commitment], reference: datetime | None = None
) -> float:
    """Sum estimate_hours for commitments due today with status planned or started."""
    ref = reference or now()
    today_str = ref.strftime("%Y-%m-%d")
    total = 0.0
    for c in commitments:
        if c.deadline.strftime("%Y-%m-%d") == today_str and c.status in (
            Status.PLANNED,
            Status.STARTED,
        ):
            total += c.estimate_hours
    return total


def remaining_hours(
    commitments: list[Commitment], reference: datetime | None = None
) -> float:
    """Sum estimate_hours for commitments due today with status planned or started."""
    ref = reference or now()
    today_str = ref.strftime("%Y-%m-%d")
    total = 0.0
    for c in commitments:
        if c.deadline.strftime("%Y-%m-%d") == today_str and c.status in (
            Status.PLANNED,
            Status.STARTED,
        ):
            total += c.estimate_hours
    return total


def calculate_daily_risk(
    remaining: float,
    available_hours: float = AVAILABLE_WORK_HOURS,
) -> str:
    """
    Calculate risk level from remaining hours vs available work hours.

    risk_ratio = remaining / available
    LOW: < 0.6, MEDIUM: 0.6-1.0, HIGH: > 1.0
    """
    if available_hours <= 0:
        return "HIGH"
    ratio = remaining / available_hours
    if ratio < 0.6:
        return "LOW"
    if ratio <= 1.0:
        return "MEDIUM"
    return "HIGH"
