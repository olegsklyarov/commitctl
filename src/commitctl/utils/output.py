"""Console output formatting."""

import os

from commitctl.domain.models import Commitment


def _supports_color() -> bool:
    """Check if ANSI colors should be used."""
    return "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"


def format_commitment(c: Commitment) -> str:
    """Format single commitment as aligned monospace line."""
    status = c.status.value.upper()
    return f"[{c.id}] {c.title:<20} {c.estimate_hours}h   {status}"


def format_commitment_list(commitments: list[Commitment]) -> str:
    """Format list of commitments."""
    return "\n".join(format_commitment(c) for c in commitments)


def format_today(
    *,
    commitments_count: int,
    started_count: int,
    remaining_hours: float,
    risk_level: str,
    xp: int | None = None,
) -> str:
    """Format daily state summary."""
    lines = [
        f"Commitments: {commitments_count}",
        f"Started: {started_count}",
        f"Remaining hours: {remaining_hours}",
        f"Risk level: {risk_level}",
    ]
    if xp is not None:
        lines.append(f"XP: {xp}")
    return "\n".join(lines)
