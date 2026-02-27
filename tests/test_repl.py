"""Tests for REPL mode."""

from unittest.mock import MagicMock, patch

from commitctl.cli.commands import dispatch
from commitctl.cli.parser import create_parser
from commitctl.services import CommitmentService


def test_repl_command_blocked_when_already_in_repl(
    service: CommitmentService,
) -> None:
    """Cannot re-enter REPL when already in REPL mode."""
    args = create_parser().parse_args(["repl"])
    with patch("commitctl.repl.run_repl", MagicMock()) as mock_run_repl:
        result = dispatch(args, service=service, in_repl=True)
    mock_run_repl.assert_not_called()
    assert result == 1
