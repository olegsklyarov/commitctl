"""Commitment service - core business logic."""

from contextlib import closing
from datetime import datetime
from pathlib import Path

from commitctl.db import (
    get_by_id,
    get_connection,
    insert_commitment,
    list_active,
    list_for_today,
    list_overdue_planned_or_started,
    update_status,
)
from commitctl.domain.enums import CommitmentType, Status
from commitctl.domain.models import Commitment
from commitctl.services.lifecycle import validate_completion, validate_start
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
        with self._conn() as conn:
            c = get_by_id(conn, commitment_id)
            if c is None:
                raise ValueError(f"Commitment {commitment_id} not found")
            validate_start(c)
            update_status(
                conn,
                commitment_id,
                Status.STARTED,
                started_at=now(),
            )
            c = get_by_id(conn, commitment_id)
            assert c is not None
            return c

    def done(self, commitment_id: int) -> Commitment:
        """Complete commitment."""
        with self._conn() as conn:
            c = get_by_id(conn, commitment_id)
            if c is None:
                raise ValueError(f"Commitment {commitment_id} not found")
            validate_completion(c)
            update_status(
                conn,
                commitment_id,
                Status.DONE,
                completed_at=now(),
            )
            c = get_by_id(conn, commitment_id)
            assert c is not None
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
