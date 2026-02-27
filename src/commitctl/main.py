"""Main entry point for commitctl CLI."""

import sys

from commitctl.cli import create_parser, dispatch


def main() -> None:
    """Run CLI."""
    parser = create_parser()
    args = parser.parse_args()
    exit_code = dispatch(args)
    sys.exit(exit_code)
