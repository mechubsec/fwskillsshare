#!/usr/bin/env python3
"""Check that check-lab-identifiers.py catches each pattern and allows placeholders."""

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_lab_identifiers", Path(__file__).with_name("check-lab-identifiers.py")
)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

# Inherited GIT_ variables (set inside hooks) would aim git at the real repository.
for key in [key for key in os.environ if key.startswith("GIT_")]:
    del os.environ[key]


class LabIdentifierTests(unittest.TestCase):
    def scan(self, name: str, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text, encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            return checker.findings(root)

    def test_identifiers_are_reported(self):
        # Split literals so this file does not trip the check itself.
        for text in (
            "cd /home/" + "alice/repo",
            "see ~/home" + "lab/notes",
            "cat /etc/" + "jmcp/devices.json",
            "qm start " + "221",
            "qm config " + "221",
            "VMs " + "340/341",
            "dev tap" + "221i3",
            "log host 192.168." + "1.210",
        ):
            with self.subTest(text=text):
                self.assertEqual(len(self.scan("notes.md", text)), 1)

    def test_this_repository_is_clean(self):
        self.assertEqual(checker.findings(Path(__file__).resolve().parents[1]), [])

    def test_placeholders_and_skill_examples_pass(self):
        self.assertEqual(self.scan("notes.md", "/home/user/x /home/you/y /var/home/admin qm start <vmid> VMID 100 tap101i3 192.0.2.1"), [])
        self.assertEqual(self.scan("skills/a/SKILL.md", "192.168." + "1.10"), [])


if __name__ == "__main__":
    unittest.main()
