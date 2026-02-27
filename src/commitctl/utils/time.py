"""Time utilities for deadline parsing."""

from datetime import datetime, timedelta
from typing import Callable

# Injected for tests; default is datetime.now
_now: Callable[[], datetime] = datetime.now


def now() -> datetime:
    """Current time. Overridable for tests."""
    return _now()


def set_now_provider(provider: Callable[[], datetime]) -> None:
    """Set the now provider (for tests)."""
    global _now
    _now = provider


def reset_now_provider() -> None:
    """Reset to default datetime.now."""
    global _now
    _now = datetime.now


def parse_deadline(s: str, reference: datetime | None = None) -> datetime:
    """
    Parse deadline string to datetime.

    Supported formats:
    - today -> end of today (23:59:59)
    - tomorrow -> end of tomorrow
    - 18:00 or 18:00:00 -> today at that time
    - 2025-02-28 -> that day at 23:59:59
    """
    ref = reference or now()
    s_lower = s.strip().lower()

    if s_lower == "today":
        return ref.replace(hour=23, minute=59, second=59, microsecond=0)
    if s_lower == "tomorrow":
        day = ref.date() + timedelta(days=1)
        return datetime(day.year, day.month, day.day, 23, 59, 59, 0)

    # Time only: HH:MM or HH:MM:SS
    if ":" in s and "-" not in s:
        parts = s.split(":")
        hour = int(parts[0])
        minute = int(parts[1]) if len(parts) > 1 else 0
        second = int(parts[2]) if len(parts) > 2 else 0
        return ref.replace(hour=hour, minute=minute, second=second, microsecond=0)

    # Date: YYYY-MM-DD
    try:
        day = datetime.strptime(s.strip(), "%Y-%m-%d").date()
        return datetime(day.year, day.month, day.day, 23, 59, 59, 0)
    except ValueError:
        pass

    raise ValueError(f"Cannot parse deadline: {s!r}")
