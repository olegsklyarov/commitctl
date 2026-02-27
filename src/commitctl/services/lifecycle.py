"""Lifecycle validation for commitment transitions."""

from commitctl.domain.enums import Status
from commitctl.domain.models import Commitment


class LifecycleError(Exception):
    """Invalid lifecycle transition."""

    pass


def validate_start(commitment: Commitment) -> None:
    """Validate that commitment can be started. Raises LifecycleError if not."""
    if commitment.status != Status.PLANNED:
        raise LifecycleError(
            f"Cannot start: status {commitment.status.value}, must be planned"
        )


def validate_completion(commitment: Commitment) -> None:
    """Validate that commitment can be completed. Raises LifecycleError if not."""
    if commitment.status != Status.STARTED:
        raise LifecycleError(
            f"Cannot complete: status {commitment.status.value}, must be started"
        )
