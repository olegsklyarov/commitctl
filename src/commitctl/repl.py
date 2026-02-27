"""Interactive REPL mode."""

import readline
import shlex

from commitctl.cli import parser
from commitctl.cli.commands import dispatch
from commitctl.config import DATA_DIR
from commitctl.services import CommitmentService

HISTORY_FILE = DATA_DIR / ".commitctl_history"
ALIASES = {"t": "take", "s": "start", "d": "done", "ls": "list"}


def _setup_history() -> None:
    """Configure readline history."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        path = str(HISTORY_FILE)
        readline.read_history_file(path)
        readline.set_history_length(500)
    except (FileNotFoundError, OSError):
        pass


def _save_history() -> None:
    """Save readline history."""
    try:
        readline.write_history_file(str(HISTORY_FILE))
    except OSError:
        pass


def _resolve_command(cmd: str) -> str:
    """Expand alias to full command name."""
    return ALIASES.get(cmd, cmd)


def _setup_completer(service: CommitmentService) -> None:
    """Setup tab completion for commands and commitment IDs."""
    options: list[str] = []

    def complete(text: str, state: int) -> str | None:
        nonlocal options
        commands = ["take", "start", "done", "list", "today", "expire", "quit", "exit"]
        commands.extend(ALIASES.keys())
        line = readline.get_line_buffer()
        parts = shlex.split(line) if line else []
        if state == 0:
            if not parts or (len(parts) == 1 and text):
                options = sorted(set(c for c in commands if c.startswith(text)))
            elif (
                len(parts) >= 1
                and parts[0] in ("start", "s", "done", "d")
                and len(parts) <= 2
            ):
                options = [
                    str(c.id)
                    for c in service.list_active()
                    if str(c.id).startswith(text)
                ]
            else:
                options = []
        if state < len(options):
            return options[state]
        return None

    readline.set_completer(complete)
    readline.parse_and_bind("tab: complete")


def _parse_repl_input(line: str) -> list[str] | None:
    """Parse REPL input into argv-like list. Returns None for empty/comment."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    try:
        return shlex.split(line)
    except ValueError:
        return None


def run_repl(service: CommitmentService | None = None) -> None:
    """Run interactive REPL loop."""
    svc = service or CommitmentService()
    _setup_history()
    _setup_completer(svc)

    arg_parser = parser.create_parser()

    print("Commitment Tracker REPL. Type 'quit' or 'exit' to exit.")
    while True:
        try:
            line = input("tracker> ")
        except EOFError:
            print()
            break
        except KeyboardInterrupt:
            print()
            continue

        parts = _parse_repl_input(line)
        if parts is None:
            continue

        cmd_raw = parts[0]
        if cmd_raw.lower() in ("quit", "exit", "q"):
            break

        cmd = _resolve_command(cmd_raw)
        parts[0] = cmd

        try:
            args = arg_parser.parse_args(parts)
            exit_code = dispatch(args, service=svc, in_repl=True)
            if exit_code != 0:
                pass  # Error already printed
        except SystemExit:
            # argparse prints help; don't exit REPL
            continue

    _save_history()
