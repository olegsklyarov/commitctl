"""Domain models."""

from dataclasses import dataclass
from datetime import datetime

from commitctl.domain.enums import CommitmentType, Status


@dataclass
class Commitment:
    """A work commitment with measurable deliverable and deadline."""

    id: int
    title: str
    deliverable: str
    estimate_hours: float
    deadline: datetime
    taken_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    status: Status
    type: CommitmentType = CommitmentType.WORK
