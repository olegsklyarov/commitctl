"""CLI layer."""

from commitctl.cli.commands import dispatch
from commitctl.cli.parser import create_parser

__all__ = ["create_parser", "dispatch"]
