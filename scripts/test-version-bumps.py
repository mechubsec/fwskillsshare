#!/usr/bin/env python3
"""Tests for check-version-bumps.py, run against throwaway git repos."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check-version-bumps.py"

# Ignore the developer's global config and signing setup. Drop inherited GIT_*
# variables too: git sets them for hooks, and they would aim the fixtures at
# the real repository.
GIT_ENV = {
    **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
}


def skill_md(version: str) -> str:
    """Return a minimal SKILL.md with the given metadata.version."""
    return f'---\nname: demo\nmetadata:\n  version: "{version}"\n---\nbody\n'


class VersionBumpTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        self.git("init", "-q")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "tag.gpgsign", "false")
        self.write("skills/alpha/SKILL.md", skill_md("0.2.9"))
        self.write("skills/alpha/references/r.md", "ref\n")
        self.write("skills/beta/SKILL.md", skill_md("1.0.0"))
        self.write("skills/inventory.json", "[]\n")

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.repo, env=GIT_ENV, check=True,
                       capture_output=True)

    def write(self, rel: str, text: str) -> None:
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def tag_release(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "release")
        self.git("tag", "v1.0.0")

    def check(self) -> subprocess.CompletedProcess:
        return subprocess.run(["python3", str(CHECKER), "--root", str(self.repo)],
                              env=GIT_ENV, capture_output=True, text=True)

    def assert_fails_naming(self, result: subprocess.CompletedProcess, *needles: str) -> None:
        self.assertNotEqual(result.returncode, 0, result.stdout)
        for needle in needles:
            self.assertIn(needle, result.stdout + result.stderr)

    def test_inherited_git_dir_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            decoy = Path(tmp)
            subprocess.run(["git", "init", "-q", str(decoy)], env=GIT_ENV, check=True)
            result = subprocess.run(
                ["python3", __file__, "VersionBumpTests.test_unchanged_passes"],
                env={
                    # Filtered here too, so a regression in GIT_ENV can only
                    # reach the decoy.
                    **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                    "GIT_DIR": str(decoy / ".git"),
                },
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            refs = subprocess.run(["git", "for-each-ref"], cwd=decoy, env=GIT_ENV,
                                  capture_output=True, text=True, check=True)
            self.assertEqual(refs.stdout, "")

    def test_unchanged_passes(self) -> None:
        self.tag_release()
        self.assertEqual(self.check().returncode, 0)

    def test_changed_without_bump_fails(self) -> None:
        self.tag_release()
        self.write("skills/alpha/SKILL.md", skill_md("0.2.9") + "more\n")
        self.assert_fails_naming(self.check(), "alpha", "v1.0.0", "0.2.9")

    def test_changed_with_bump_passes(self) -> None:
        self.tag_release()
        self.write("skills/alpha/SKILL.md", skill_md("0.2.10") + "more\n")
        self.assertEqual(self.check().returncode, 0)

    def test_changed_with_lower_version_fails(self) -> None:
        self.tag_release()
        self.write("skills/alpha/SKILL.md", skill_md("0.2.8") + "more\n")
        self.assert_fails_naming(self.check(), "alpha")

    def test_references_only_change_fails(self) -> None:
        self.tag_release()
        self.write("skills/alpha/references/r.md", "changed\n")
        self.assert_fails_naming(self.check(), "alpha")

    def test_new_skill_passes(self) -> None:
        self.tag_release()
        self.write("skills/gamma/SKILL.md", skill_md("0.1.0"))
        self.assertEqual(self.check().returncode, 0)

    def test_removed_skill_ignored(self) -> None:
        self.tag_release()
        (self.repo / "skills/beta/SKILL.md").unlink()
        self.assertEqual(self.check().returncode, 0)

    def test_numeric_compare_0_2_9_to_0_2_10(self) -> None:
        self.tag_release()
        self.write("skills/alpha/references/r.md", "changed\n")
        self.write("skills/alpha/SKILL.md", skill_md("0.2.10"))
        self.assertEqual(self.check().returncode, 0)

    def test_committed_change_without_bump_fails(self) -> None:
        self.tag_release()
        self.write("skills/beta/references/new.md", "x\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")
        self.assert_fails_naming(self.check(), "beta")

    def test_no_tag_fails_clearly(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")
        self.assert_fails_naming(self.check(), "no release tag")


if __name__ == "__main__":
    unittest.main()
