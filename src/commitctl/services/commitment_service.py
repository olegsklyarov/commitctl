"""Commitment service - core business logic."""

from contextlib import closing
from datetime import datetime
from pathlib import Path

from commitctl.db import (
    count_starts_before,
    get_by_id,
    get_connection,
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
from commitctl.domain.enums import CommitmentType, Status
from commitctl.domain.models import Commitment
from commitctl.services.lifecycle import validate_completion, validate_start
from commitctl.services.xp_engine import (
    calculate_accuracy,
    calculate_done_xp,
    calculate_start_xp,
    should_award_daily_bonus,
)
from commitctl.utils.time import now, parse_deadline


class CommitmentService:
    """Service for managing commitments."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self._db_path = db_path

    def _conn(self):
        return closing(get_connection(self._db_path))

    def take(
        self,
        title: str,
        estimate_hours: float,
        deadline: str | datetime,
        *,
        deliverable: str | None = None,
        type: str = "work",
    ) -> Commitment:
        """Create new commitment with status=planned."""
        if isinstance(deadline, str):
            deadline_dt = parse_deadline(deadline)
        else:
            deadline_dt = deadline

        taken_at = now()
        deliverable_val = deliverable or title
        type_enum = (
            CommitmentType(type)
            if type in ("work", "strategic")
            else CommitmentType.WORK
        )

        with self._conn() as conn:
            cid = insert_commitment(
                conn,
                title=title,
                deliverable=deliverable_val,
                estimate_hours=estimate_hours,
                type=type_enum.value,
                taken_at=taken_at,
                deadline=deadline_dt,
                status=Status.PLANNED,
            )
            c = get_by_id(conn, cid)
            assert c is not None
            return c

    def start(self, commitment_id: int) -> Commitment:
        """Start work on commitment."""
        started_at = now()
        with self._conn() as conn:
            c = get_by_id(conn, commitment_id)
            if c is None:
                raise ValueError(f"Commitment {commitment_id} not found")
            validate_start(c)
            is_first = count_starts_before(conn, started_at) == 0
            xp = calculate_start_xp(c, started_at, is_first)
            update_status(
                conn,
                commitment_id,
                Status.STARTED,
                started_at=started_at,
            )
            insert_xp_event(
                conn,
                commitment_id=commitment_id,
                event_type="start",
                xp=xp,
                created_at=started_at,
            )
            c = get_by_id(conn, commitment_id)
            assert c is not None
            return c

    def done(self, commitment_id: int) -> Commitment:
        """Complete commitment."""
        completed_at = now()
        with self._conn() as conn:
            c = get_by_id(conn, commitment_id)
            if c is None:
                raise ValueError(f"Commitment {commitment_id} not found")
            validate_completion(c)
            update_status(
                conn,
                commitment_id,
                Status.DONE,
                completed_at=completed_at,
            )
            c = get_by_id(conn, commitment_id)
            assert c is not None
            xp = calculate_done_xp(c)
            if xp > 0:
                insert_xp_event(
                    conn,
                    commitment_id=commitment_id,
                    event_type="done",
                    xp=xp,
                    created_at=completed_at,
                )
            return c

    def list_active(self) -> list[Commitment]:
        """List non-expired commitments."""
        with self._conn() as conn:
            return list_active(conn)

    def list_today(self) -> list[Commitment]:
        """List commitments due today with status planned or started."""
        with self._conn() as conn:
            today_str = now().strftime("%Y-%m-%d")
            return list_for_today(conn, today_str)

    def expire_overdue(self) -> int:
        """Expire commitments with deadline < now. Returns count expired."""
        n = now()
        with self._conn() as conn:
            ids = list_overdue_planned_or_started(conn, n)
            for cid in ids:
                update_status(conn, cid, Status.EXPIRED)
            return len(ids)

    def maybe_award_daily_bonus(self) -> int:
        """
        Award +5 XP if accuracy > 0.8 for today's done commitments and not yet awarded.
        Returns XP awarded (0 or 5).
        """
        n = now()
        today_str = n.strftime("%Y-%m-%d")
        with self._conn() as conn:
            if has_daily_bonus_for_date(conn, today_str):
                return 0
            done = list_done_for_date(conn, today_str)
            if not done:
                return 0
            accuracy = calculate_accuracy(done)
            if not should_award_daily_bonus(accuracy):
                return 0
            insert_xp_event(
                conn,
                commitment_id=None,
                event_type="daily_bonus",
                xp=5,
                created_at=n,
            )
            return 5

    def get_total_xp(self) -> int:
        """Total XP from all events."""
        with self._conn() as conn:
            return get_total_xp(conn)
