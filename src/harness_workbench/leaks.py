"""Looks for the secrets that were left in a harness, without ever showing them."""

import os
import re
from pathlib import Path

from .shared import PERSONAL_FILES

# Only formats that nothing else has: a warning that is often wrong is soon ignored.
SECRETS = {
    "Anthropic key": r"\bsk-ant-[\w-]{20,}",
    "OpenAI key": r"\bsk-(?:proj|svcacct|admin)-[\w-]{20,}",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{60,})",
    "GitLab token": r"\bglpat-[\w-]{20,}",
    "AWS key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "Google key": r"\bAIza[\w-]{35}",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{20,}",
    "Stripe key": r"\b[sr]k_live_[A-Za-z0-9]{20,}",
    "private key": r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----(?:\\n|\s)+[A-Za-z0-9+/]{40,}",
}
# What an example of the documentation looks like.
EXAMPLE = re.compile(r"example|your|(.)\1{5}", re.I)
# Larger files are data, not instructions.
LARGEST = 1_000_000


def warnings(names, harness):
    """Where the secrets are in these files of the harness. Their value is never in the text."""
    found = []
    for path, shown in _files(names, Path(harness)):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for kind, pattern in SECRETS.items():
            for match in re.finditer(pattern, text):
                if kind == "private key" or not EXAMPLE.search(match[0]):
                    line = text.count("\n", 0, match.start()) + 1
                    found.append(f"{shown}, line {line}: this looks like a real secret ({kind}). The agent "
                                 "can read it, and each campaign in outputs/ keeps a copy")
    return found


def _files(names, harness):
    """The files that a run copies, once each, even when several links lead to them."""
    root, seen = harness.resolve(), set()

    def visit(path):
        real = path.resolve()
        if path.name in PERSONAL_FILES or real in seen:
            return
        seen.add(real)
        if path.is_dir():
            for name in sorted(os.listdir(path)):
                yield from visit(path / name)
        elif path.is_file() and path.stat().st_size <= LARGEST:
            yield path, (real.relative_to(root) if real.is_relative_to(root) else path.relative_to(harness))

    for name in names:
        yield from visit(harness / name)
