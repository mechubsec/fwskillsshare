#!/usr/bin/env python3
"""Fail when a skill changed since the latest release tag without a version bump.

CONTRIBUTING.md requires every change to a skill to bump `metadata.version`.
Nothing enforced it: two merged PRs touched all skills with no bump. This
compares each `skills/<name>/` (working tree, including untracked files) with
the latest `v*` tag reachable from HEAD. Needs full history (`fetch-depth: 0`);
with no reachable tag it fails rather than silently passing.

Upstream-only: downstream content is rewritten and carries its own tags.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r'^  version:\s*"(\d+)\.(\d+)\.(\d+)"\s*$', re.MULTILINE)


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    """Run git in root without raising."""
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def parse_version(skill_md_text: str) -> tuple[int, int, int] | None:
    """Return metadata.version as an int tuple (numeric compare), or None."""
    match = VERSION_RE.search(skill_md_text)
    return tuple(int(part) for part in match.groups()) if match else None


def changed_skills(root: Path, tag: str) -> set[str]:
    """Names of skills with any file changed, added or removed since tag."""
    tracked = git(root, "diff", "--name-only", tag, "--", "skills")
    untracked = git(root, "ls-files", "--others", "--exclude-standard", "--", "skills")
    # A failed git call prints nothing, which would read as "nothing changed".
    tracked.check_returncode()
    untracked.check_returncode()
    names = set()
    for line in (tracked.stdout + untracked.stdout).splitlines():
        parts = line.split("/")
        if len(parts) >= 3:  # skip skills/inventory.json and other top-level files
            names.add(parts[1])
    return names


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root

    described = git(root, "describe", "--tags", "--abbrev=0", "--match", "v[0-9]*")
    if described.returncode != 0:
        print("ERROR: no release tag (v*) reachable from HEAD; cannot check version bumps. "
              "Fetch full history and tags (actions/checkout fetch-depth: 0).", file=sys.stderr)
        return 2
    tag = described.stdout.strip()

    failures = []
    for name in sorted(changed_skills(root, tag)):
        skill_file = root / "skills" / name / "SKILL.md"
        if not skill_file.is_file():
            continue  # removed skill
        old = git(root, "show", f"{tag}:skills/{name}/SKILL.md")
        if old.returncode != 0:
            continue  # new skill
        new_version = parse_version(skill_file.read_text(encoding="utf-8"))
        old_version = parse_version(old.stdout)
        if new_version is None:
            failures.append(f"{name}: metadata.version missing or malformed")
        elif old_version is not None and new_version <= old_version:
            dotted = ".".join(map(str, new_version))
            failures.append(f"{name}: changed since {tag} but version is still/below {dotted}; bump it")

    for failure in failures:
        print(f"ERROR: {failure}")
    if failures:
        return 1
    print(f"OK: every changed skill bumped its version since {tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
