"""Database layer."""

from commitctl.db.connection import get_connection
from commitctl.db.repository import (
    count_starts_before,
    get_by_id,
    get_total_xp,
    has_daily_bonus_for_date,
    insert_commitment,
    insert_xp_event,
    list_active,
    list_done_for_date,
    list_for_today,
    list_overdue_planned_or_started,
    update_status,
)

__all__ = [
    "count_starts_before",
    "get_connection",
    "get_by_id",
    "get_total_xp",
    "has_daily_bonus_for_date",
    "insert_commitment",
    "insert_xp_event",
    "list_active",
    "list_done_for_date",
    "list_for_today",
    "list_overdue_planned_or_started",
    "update_status",
]
