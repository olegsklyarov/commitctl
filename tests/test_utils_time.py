"""Tests for utils.time."""

from datetime import datetime

import pytest

from commitctl.utils.time import parse_deadline


def test_parse_deadline_today() -> None:
    """parse_deadline('today') returns end of today."""
    ref = datetime(2025, 2, 27, 12, 0, 0)
    result = parse_deadline("today", reference=ref)
    assert result == datetime(2025, 2, 27, 23, 59, 59)


def test_parse_deadline_tomorrow() -> None:
    """parse_deadline('tomorrow') returns end of tomorrow."""
    ref = datetime(2025, 2, 27, 12, 0, 0)
    result = parse_deadline("tomorrow", reference=ref)
    assert result == datetime(2025, 2, 28, 23, 59, 59)


def test_parse_deadline_time_only() -> None:
    """parse_deadline('18:00') returns today at that time."""
    ref = datetime(2025, 2, 27, 12, 0, 0)
    result = parse_deadline("18:00", reference=ref)
    assert result == datetime(2025, 2, 27, 18, 0, 0)


def test_parse_deadline_time_with_seconds() -> None:
    """parse_deadline('18:30:45') returns today at that time."""
    ref = datetime(2025, 2, 27, 12, 0, 0)
    result = parse_deadline("18:30:45", reference=ref)
    assert result == datetime(2025, 2, 27, 18, 30, 45)


def test_parse_deadline_date() -> None:
    """parse_deadline('2025-02-28') returns end of that day."""
    ref = datetime(2025, 2, 27, 12, 0, 0)
    result = parse_deadline("2025-02-28", reference=ref)
    assert result == datetime(2025, 2, 28, 23, 59, 59)


def test_parse_deadline_invalid() -> None:
    """parse_deadline raises ValueError for invalid input."""
    with pytest.raises(ValueError, match="Cannot parse deadline"):
        parse_deadline("invalid-date-format")
