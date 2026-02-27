"""CLI command handlers."""

import sys

from commitctl.domain.enums import Status
from commitctl.services import CommitmentService
from commitctl.services.lifecycle import LifecycleError
from commitctl.services.risk_engine import calculate_daily_risk, remaining_hours
from commitctl.utils.output import format_commitment_list, format_today


def _get_service(db_path=None) -> CommitmentService:
    return CommitmentService(db_path=db_path)


def cmd_take(args: object, service: CommitmentService | None = None) -> int:
    """Handle 'take' command. Returns exit code."""
    svc = service or _get_service()
    title = getattr(args, "title", "")
    hours = getattr(args, "hours", 0.0)
    deadline = getattr(args, "deadline", "")
    try:
        c = svc.take(title, hours, deadline)
        print(f"Created [{c.id}] {c.title}")
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_start(args: object, service: CommitmentService | None = None) -> int:
    """Handle 'start' command. Returns exit code."""
    svc = service or _get_service()
    cid = getattr(args, "id", 0)
    try:
        c = svc.start(cid)
        print(f"Started [{c.id}] {c.title}")
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except LifecycleError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_done(args: object, service: CommitmentService | None = None) -> int:
    """Handle 'done' command. Returns exit code."""
    svc = service or _get_service()
    cid = getattr(args, "id", 0)
    try:
        c = svc.done(cid)
        print(f"Done [{c.id}] {c.title}")
        return 0
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except LifecycleError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_list(service: CommitmentService | None = None) -> int:
    """Handle 'list' command. Returns exit code."""
    svc = service or _get_service()
    items = svc.list_active()
    if not items:
        print("No active commitments.")
        return 0
    print(format_commitment_list(items))
    return 0


def cmd_today(service: CommitmentService | None = None) -> int:
    """Handle 'today' command. Returns exit code."""
    svc = service or _get_service()
    svc.maybe_award_daily_bonus()
    today_items = svc.list_today()
    remaining = remaining_hours(today_items)
    risk = calculate_daily_risk(remaining)
    started_count = sum(1 for c in today_items if c.status == Status.STARTED)
    total_xp = svc.get_total_xp()
    print(
        format_today(
            commitments_count=len(today_items),
            started_count=started_count,
            remaining_hours=remaining,
            risk_level=risk,
            xp=total_xp,
        )
    )
    return 0


def cmd_expire(service: CommitmentService | None = None) -> int:
    """Handle 'expire' command. Returns exit code."""
    svc = service or _get_service()
    count = svc.expire_overdue()
    print(f"Expired {count} commitment(s)")
    return 0


def dispatch(
    args: object,
    service: CommitmentService | None = None,
    *,
    in_repl: bool = False,
) -> int:
    """Dispatch parsed args to command handler. Returns exit code."""
    cmd = getattr(args, "command", None)
    if cmd == "take":
        return cmd_take(args, service)
    if cmd == "start":
        return cmd_start(args, service)
    if cmd == "done":
        return cmd_done(args, service)
    if cmd == "list":
        return cmd_list(service)
    if cmd == "today":
        return cmd_today(service)
    if cmd == "expire":
        return cmd_expire(service)
    if cmd == "repl":
        if in_repl:
            print("Already in REPL mode.", file=sys.stderr)
            return 1
        from commitctl.repl import run_repl

        run_repl(service)
        return 0
    return 1
