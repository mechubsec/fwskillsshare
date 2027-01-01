#!/usr/bin/env python3
"""Fail when a tracked text file carries an identifier from a private lab.

The patterns are deliberately generic, so that the check itself names no host.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "home directory": re.compile(r"(?<![\w./])/home/(?!(?:user|you|admin)(?![\w-]))[A-Za-z]\w*"),
    "private lab file": re.compile(r"~/(?:homelab|\.claude/infra)\b|/etc/" r"jmcp\b"),
    # 100-109 are the example ids.
    "numeric VM id": re.compile(
        r"(?:\b(?:qm|pct) [a-z]+ |\bVM(?:ID)?s? |\btap)(?!10\d(?!\d))\d{3,}"
    ),
}
# Skills and evals use this range as a generic example; run records must not.
RECORD_ADDRESS = re.compile(r"\b192\.168\.1\.\d{1,3}\b")
EXAMPLE_DIRS = ("skills", "evals")


def findings(root: Path) -> list[str]:
    """Return one `path:line: kind` entry per match in the files tracked under root."""
    names = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True, text=True
    ).stdout.split("\0")
    found = []
    for name in filter(None, names):
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        patterns = dict(PATTERNS)
        if Path(name).parts[0] not in EXAMPLE_DIRS:
            patterns["private address in a record"] = RECORD_ADDRESS
        for number, line in enumerate(text.splitlines(), start=1):
            found.extend(
                f"{name}:{number}: {kind}" for kind, pattern in patterns.items() if pattern.search(line)
            )
    return found


def main() -> int:
    """Check the repository holding this script."""
    found = findings(Path(__file__).resolve().parents[1])
    for entry in found:
        print(f"ERROR: {entry}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
