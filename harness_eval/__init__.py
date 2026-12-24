"""HarnessEval: test the agents of a harness."""

from pathlib import Path

__version__ = "0.1.0"

ROOT = Path(__file__).resolve().parent.parent


class UserError(Exception):
    """A problem that the user can fix. Its message is shown as it is."""
