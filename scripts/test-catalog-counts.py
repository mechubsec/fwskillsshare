#!/usr/bin/env python3
"""Unit tests for the README catalog version-column check."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "check_catalog_counts", ROOT / "scripts" / "check-catalog-counts.py"
)
checker = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(checker)


def row(name: str, version: str) -> str:
    return f"| [{name}](./skills/{name}/SKILL.md) | {version} | desc |\n"


class CatalogRowTests(unittest.TestCase):
    versions = {"a": "1.2.3", "b": "0.1.0"}

    def errors(self, text: str) -> list[str]:
        return checker.check_readme_catalog_rows(text, self.versions)

    def test_matching_rows_pass(self) -> None:
        self.assertEqual(self.errors(row("a", "1.2.3") + row("b", "0.1.0 draft")), [])

    def test_stale_version_fails(self) -> None:
        errors = self.errors(row("a", "1.2.2") + row("b", "0.1.0 draft"))
        self.assertEqual(len(errors), 1)
        self.assertIn("a", errors[0])

    def test_missing_draft_marker_fails(self) -> None:
        self.assertEqual(len(self.errors(row("a", "1.2.3") + row("b", "0.1.0"))), 1)

    def test_draft_on_stable_fails(self) -> None:
        self.assertEqual(len(self.errors(row("a", "1.2.3 draft") + row("b", "0.1.0 draft"))), 1)

    def test_missing_row_fails(self) -> None:
        errors = self.errors(row("a", "1.2.3"))
        self.assertEqual(len(errors), 1)
        self.assertIn("b", errors[0])

    def test_duplicate_row_fails(self) -> None:
        self.assertEqual(len(self.errors(row("a", "1.2.3") * 2 + row("b", "0.1.0 draft"))), 1)

    def test_row_for_unknown_skill_fails(self) -> None:
        text = row("a", "1.2.3") + row("b", "0.1.0 draft") + row("zzz", "1.0.0")
        self.assertEqual(len(self.errors(text)), 1)


if __name__ == "__main__":
    unittest.main()
