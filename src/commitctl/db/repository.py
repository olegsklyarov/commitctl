"""Repository for commitment persistence."""

import sqlite3
from datetime import datetime

from commitctl.domain.enums import CommitmentType, Status
from commitctl.domain.models import Commitment


def _row_to_commitment(row: sqlite3.Row) -> Commitment:
    def parse_dt(s: str | None) -> datetime | None:
        if s is None:
            return None
        return datetime.fromisoformat(s)

    return Commitment(
        id=row["id"],
        title=row["title"],
        deliverable=row["deliverable"],
        estimate_hours=row["estimate_hours"],
        deadline=parse_dt(row["deadline"]) or datetime.min,
        taken_at=parse_dt(row["taken_at"]) or datetime.min,
        started_at=parse_dt(row["started_at"]),
        completed_at=parse_dt(row["completed_at"]),
        status=Status(row["status"]),
        type=CommitmentType(row["type"]) if row["type"] else CommitmentType.WORK,
    )


def insert_commitment(
    conn: sqlite3.Connection,
    *,
    title: str,
    deliverable: str,
    estimate_hours: float,
    type: str,
    taken_at: datetime,
    deadline: datetime,
    status: Status,
) -> int:
    """Insert commitment and return its id."""
    cursor = conn.execute(
        """INSERT INTO commitments (
            title, deliverable, estimate_hours, type,
            taken_at, deadline, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            title,
            deliverable,
            estimate_hours,
            type,
            taken_at.isoformat(),
            deadline.isoformat(),
            status.value,
        ),
    )
    conn.commit()
    return cursor.lastrowid or 0


def get_by_id(conn: sqlite3.Connection, commitment_id: int) -> Commitment | None:
    """Get commitment by id."""
    row = conn.execute(
        "SELECT * FROM commitments WHERE id = ?",
        (commitment_id,),
    ).fetchone()
    if row is None:
        return None
    return _row_to_commitment(row)


def update_status(
    conn: sqlite3.Connection,
    commitment_id: int,
    status: Status,
    *,
    started_at: datetime | None = None,
    completed_at: datetime | None = None,
) -> None:
    """Update commitment status and optionally timestamps."""
    updates: list[str] = ["status = ?"]
    params: list[object] = [status.value]

    if started_at is not None:
        updates.append("started_at = ?")
        params.append(started_at.isoformat())
    if completed_at is not None:
        updates.append("completed_at = ?")
        params.append(completed_at.isoformat())

    params.append(commitment_id)
    conn.execute(
        f"UPDATE commitments SET {', '.join(updates)} WHERE id = ?",
        params,
    )
    conn.commit()


def list_active(conn: sqlite3.Connection) -> list[Commitment]:
    """List commitments with status != expired."""
    rows = conn.execute(
        "SELECT * FROM commitments WHERE status != ? ORDER BY deadline",
        (Status.EXPIRED.value,),
    ).fetchall()
    return [_row_to_commitment(row) for row in rows]


def list_overdue_planned_or_started(
    conn: sqlite3.Connection, now: datetime
) -> list[int]:
    """Return ids with deadline < now, status planned or started."""
    rows = conn.execute(
        """SELECT id FROM commitments
         WHERE deadline < ? AND status IN (?, ?)""",
        (now.isoformat(), Status.PLANNED.value, Status.STARTED.value),
    ).fetchall()
    return [r[0] for r in rows]


def list_for_today(conn: sqlite3.Connection, date_str: str) -> list[Commitment]:
    """List commitments due on date (YYYY-MM-DD), status planned or started."""
    prefix = date_str  # deadline >= date 00:00 and < date+1 00:00
    rows = conn.execute(
        """SELECT * FROM commitments
         WHERE deadline LIKE ? AND status IN (?, ?)
         ORDER BY deadline""",
        (f"{prefix}%", Status.PLANNED.value, Status.STARTED.value),
    ).fetchall()
    return [_row_to_commitment(row) for row in rows]


def list_done_for_date(conn: sqlite3.Connection, date_str: str) -> list[Commitment]:
    """List commitments done with deadline on date (YYYY-MM-DD)."""
    prefix = date_str
    rows = conn.execute(
        """SELECT * FROM commitments
         WHERE deadline LIKE ? AND status = ?
         ORDER BY completed_at""",
        (f"{prefix}%", Status.DONE.value),
    ).fetchall()
    return [_row_to_commitment(row) for row in rows]


def count_starts_before(conn: sqlite3.Connection, before: datetime) -> int:
    """Count commitments started on same day before given datetime (first-of-day)."""
    row = conn.execute(
        """SELECT COUNT(*) FROM commitments
         WHERE started_at IS NOT NULL
         AND date(started_at) = date(?)
         AND started_at < ?""",
        (before.isoformat(), before.isoformat()),
    ).fetchone()
    return int(row[0]) if row else 0


def insert_xp_event(
    conn: sqlite3.Connection,
    *,
    commitment_id: int | None,
    event_type: str,
    xp: int,
    created_at: datetime,
) -> None:
    """Record XP award."""
    conn.execute(
        """INSERT INTO xp_events (commitment_id, event_type, xp, created_at)
         VALUES (?, ?, ?, ?)""",
        (commitment_id, event_type, xp, created_at.isoformat()),
    )
    conn.commit()


def get_total_xp(conn: sqlite3.Connection) -> int:
    """Sum all XP from xp_events."""
    row = conn.execute("SELECT COALESCE(SUM(xp), 0) FROM xp_events").fetchone()
    return int(row[0]) if row else 0


def has_daily_bonus_for_date(conn: sqlite3.Connection, date_str: str) -> bool:
    """Check if daily_bonus XP was already awarded for date."""
    row = conn.execute(
        """SELECT 1 FROM xp_events
         WHERE event_type = 'daily_bonus'
         AND date(created_at) = ?
         LIMIT 1""",
        (date_str,),
    ).fetchone()
    return row is not None
