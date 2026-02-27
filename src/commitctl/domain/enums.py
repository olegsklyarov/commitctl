"""Domain enums."""

from enum import Enum


class Status(str, Enum):
    """Commitment lifecycle status."""

    PLANNED = "planned"
    STARTED = "started"
    DONE = "done"
    EXPIRED = "expired"


class CommitmentType(str, Enum):
    """Type of commitment."""

    WORK = "work"
    STRATEGIC = "strategic"
