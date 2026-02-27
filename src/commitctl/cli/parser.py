"""CLI argument parsing."""

import argparse


def create_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser."""
    parser = argparse.ArgumentParser(
        prog="commitctl",
        description="Local CLI for tracking work commitments",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # take "<title>" <hours> <deadline>
    take_p = subparsers.add_parser("take", help="Create new commitment")
    take_p.add_argument("title", help="Commitment title (measurable deliverable)")
    take_p.add_argument("hours", type=float, help="Estimated hours")
    take_p.add_argument("deadline", help="Deadline: today, 18:00, 2025-02-28, etc.")

    # start <id>
    start_p = subparsers.add_parser("start", help="Start work on commitment")
    start_p.add_argument("id", type=int, help="Commitment ID")

    # done <id>
    done_p = subparsers.add_parser("done", help="Complete commitment")
    done_p.add_argument("id", type=int, help="Commitment ID")

    # list
    subparsers.add_parser("list", help="Show active commitments")

    # today
    subparsers.add_parser("today", help="Show daily state")

    # expire
    subparsers.add_parser("expire", help="Expire overdue commitments")

    # repl
    subparsers.add_parser("repl", help="Interactive REPL")

    return parser
