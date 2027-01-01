#!/usr/bin/env python3
"""Unit tests for the skill packages checker.

Tests the YAML frontmatter validation that catches plain-scalar hazards
such as unquoted colons and comment markers.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "check_skill_packages", ROOT / "scripts" / "check-skill-packages.py"
)
checker = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(checker)


def _author_string() -> str:
    """Join the checker's EXPECTED_AUTHORS into the metadata.author string.

    This ensures test fixtures match the checker's expectation both upstream
    and after the downstream transform rewrites the checker's author list.
    """
    return ", ".join(checker.EXPECTED_AUTHORS)


# metadata.version and metadata.author lines shared by every valid fixture.
_META_IDENTITY = f'  version: "1.0.0"\n  author: "{_author_string()}"'


# Minimal valid skill for testing
MINIMAL_VALID_SKILL = f"""---
name: test-skill
description: A minimal test skill for validation. Use when testing the checker.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill

This is a test skill.
"""

OPENAI_YAML = """display_name: "Test Skill"
short_description: "A minimal test skill for validation"
default_prompt: "Help me with $test-skill"
"""


def create_test_skill(
    tmpdir: Path,
    name: str,
    frontmatter: str,
    inventory: list[dict[str, str]],
    with_rule: bool = True,
) -> None:
    """Create a minimal test skill with given frontmatter."""
    skill_dir = tmpdir / "skills" / name
    skill_dir.mkdir(parents=True)
    rule = f"\n{checker.UNTRUSTED_CONTENT_RULE}\n" if with_rule else ""
    (skill_dir / "SKILL.md").write_text(frontmatter + rule, encoding="utf-8")

    # Create agents/openai.yaml
    agents_dir = skill_dir / "agents"
    agents_dir.mkdir()
    (agents_dir / "openai.yaml").write_text(OPENAI_YAML, encoding="utf-8")

    # Create inventory.json
    (tmpdir / "skills" / "inventory.json").write_text(
        json.dumps(inventory, indent=2), encoding="utf-8"
    )


def run_checker(tmpdir: Path) -> tuple[int, list[str]]:
    """Run the checker against a disposable skill tree."""
    original_root = checker.ROOT
    original_skills = checker.SKILLS_DIR
    original_manifest = checker.MANIFEST

    try:
        checker.ROOT = tmpdir
        checker.SKILLS_DIR = tmpdir / "skills"
        checker.MANIFEST = tmpdir / "skills" / "inventory.json"

        # Capture errors by monkey-patching the errors list
        errors: list[str] = []
        original_main = checker.main

        def patched_main() -> int:
            nonlocal errors
            # Run the real main and capture its error output
            import sys
            import io
            import contextlib

            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                status = original_main()

            # Extract error messages
            output = stderr.getvalue()
            errors = [line.removeprefix("ERROR: ") for line in output.splitlines() if line.startswith("ERROR:")]
            return status

        status = patched_main()
        return status, errors

    finally:
        checker.ROOT = original_root
        checker.SKILLS_DIR = original_skills
        checker.MANIFEST = original_manifest


class YAMLValidationTests(unittest.TestCase):
    """Test YAML frontmatter validation."""

    def test_valid_frontmatter_passes(self) -> None:
        """A normal skill with no YAML hazards should pass."""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                MINIMAL_VALID_SKILL,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            # Filter out errors not related to YAML validation
            yaml_errors = [e for e in errors if "contains" in e or "starts with" in e]
            self.assertEqual(yaml_errors, [], "Valid frontmatter should not have YAML errors")

    def test_unquoted_colon_space_is_rejected(self) -> None:
        """Frontmatter with ': ' in an unquoted value should fail."""
        frontmatter = f"""---
name: test-skill
description: Build from nodes over a server: routing mode and more. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "contains ': '" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have YAML colon error. Errors: {errors}")

    def test_unquoted_space_hash_is_rejected(self) -> None:
        """Frontmatter with ' #' in an unquoted value should fail."""
        frontmatter = f"""---
name: test-skill
description: A test skill with a #hashtag in it. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "contains ' #'" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have YAML hash error. Errors: {errors}")

    def test_dash_followed_by_space_is_rejected(self) -> None:
        """Frontmatter value starting with '- ' should fail."""
        frontmatter = f"""---
name: test-skill
description: - x is invalid. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "starts with '-'" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have dash-space error. Errors: {errors}")

    def test_at_sign_is_rejected(self) -> None:
        """Frontmatter value starting with @ should fail."""
        frontmatter = f"""---
name: test-skill
description: @mention is invalid. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "starts with '@'" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have @ error. Errors: {errors}")

    def test_flow_sequence_is_accepted(self) -> None:
        """Flow sequences like [a, b, c] should pass."""
        frontmatter = f"""---
name: test-skill
description: Valid skill description. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test, validation, flow-sequence]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            yaml_errors = [e for e in errors if "contains" in e or "starts with" in e]
            self.assertEqual(yaml_errors, [], f"Flow sequence should be valid. Errors: {errors}")

    def test_flow_mapping_is_accepted(self) -> None:
        """Flow mappings like {key: value} should pass."""
        frontmatter = f"""---
name: test-skill
description: Valid skill description. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes: {{tags: [test], priority: high}}
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            yaml_errors = [e for e in errors if "contains" in e or "starts with" in e]
            self.assertEqual(yaml_errors, [], f"Flow mapping should be valid. Errors: {errors}")

    def test_block_scalar_header_is_accepted(self) -> None:
        """Block scalar headers like | and > should pass YAML validation."""
        frontmatter = f"""---
name: test-skill
description: |
  This is a literal block scalar that spans multiple lines.
  Use when testing block scalars.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            # Only check for YAML validation errors (contains/starts with), not content validation
            yaml_errors = [e for e in errors if ("contains" in e or "starts with" in e) and "angle brackets" not in e]
            self.assertEqual(yaml_errors, [], f"Block scalar header should be valid YAML. Errors: {errors}")

    def test_plain_scalar_with_dash_no_space_is_accepted(self) -> None:
        """Plain scalars like '-Start here' (dash not followed by space) should pass."""
        frontmatter = f"""---
name: test-skill
description: -Start here with a valid plain scalar. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            yaml_errors = [e for e in errors if "contains" in e or "starts with" in e]
            self.assertEqual(yaml_errors, [], f"'-Start' plain scalar should be valid. Errors: {errors}")

    def test_right_bracket_is_rejected(self) -> None:
        """Frontmatter value starting with ] should fail."""
        frontmatter = f"""---
name: test-skill
description: ]x is invalid. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "starts with ']'" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have ] error. Errors: {errors}")

    def test_right_brace_is_rejected(self) -> None:
        """Frontmatter value starting with } should fail."""
        frontmatter = f"""---
name: test-skill
description: }}x is invalid. Use when testing.
license: MIT
metadata:
{_META_IDENTITY}
  hermes:
    tags: [test]
---

# Test Skill
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                "test-skill",
                frontmatter,
                [{"name": "test-skill", "family": "test", "reviewed": True}]
            )
            status, errors = run_checker(Path(tmpdir))
            self.assertNotEqual(status, 0, "Should fail validation")
            yaml_errors = [e for e in errors if "starts with '}'" in e]
            self.assertTrue(len(yaml_errors) > 0, f"Should have }} error. Errors: {errors}")


class AgentSkillsSpecTests(unittest.TestCase):
    """Frontmatter must satisfy the agentskills.io spec (skills-ref rules)."""

    def check_skill(self, name: str, frontmatter: str) -> tuple[int, list[str]]:
        """Run the checker on a one-skill tree whose SKILL.md is `frontmatter`."""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(
                Path(tmpdir),
                name,
                frontmatter,
                [{"name": name, "family": "test", "reviewed": True}],
            )
            return run_checker(Path(tmpdir))

    def skill_md_errors(self, errors: list[str]) -> list[str]:
        """Keep only SKILL.md errors; the one-skill tree always trips unrelated ones."""
        return [error for error in errors if "SKILL.md" in error]

    def skill_text(self, metadata_lines: str, top_extra: str = "", name: str = "test-skill") -> str:
        """Build a SKILL.md with the given metadata block body and extra top-level lines."""
        return (
            f"---\nname: {name}\n"
            "description: A minimal test skill for validation. Use when testing the checker.\n"
            f"license: MIT\n{top_extra}metadata:\n{metadata_lines}\n---\n\n# Test Skill\n"
        )

    def test_valid_skill_has_no_errors(self) -> None:
        """The spec-shaped fixture passes cleanly (hermes stays nested)."""
        _, errors = self.check_skill("test-skill", MINIMAL_VALID_SKILL)
        self.assertEqual(self.skill_md_errors(errors), [])

    def test_missing_untrusted_content_rule_is_rejected(self) -> None:
        """Every SKILL.md must carry the untrusted-content rule."""
        with tempfile.TemporaryDirectory() as tmpdir:
            create_test_skill(Path(tmpdir), "test-skill", MINIMAL_VALID_SKILL, [], with_rule=False)
            status, errors = run_checker(Path(tmpdir))
        self.assertNotEqual(status, 0)
        self.assertTrue(any("untrusted-content rule" in e for e in errors), errors)

    def test_top_level_version_is_rejected(self) -> None:
        """A top-level version key is outside the spec's allowed fields."""
        text = self.skill_text(_META_IDENTITY, top_extra="version: 1.0.0\n")
        status, errors = self.check_skill("test-skill", text)
        self.assertNotEqual(status, 0)
        self.assertTrue(any("unexpected top-level" in e for e in errors), errors)

    def test_missing_metadata_version_is_rejected(self) -> None:
        """metadata.version is required."""
        author_only = f'  author: "{_author_string()}"'
        status, errors = self.check_skill("test-skill", self.skill_text(author_only))
        self.assertNotEqual(status, 0)
        self.assertTrue(any("metadata.version" in e for e in errors), errors)

    def test_unquoted_version_is_rejected(self) -> None:
        """An unquoted version parses as a number in some YAML loaders."""
        meta = f'  version: 1.0.0\n  author: "{_author_string()}"'
        status, errors = self.check_skill("test-skill", self.skill_text(meta))
        self.assertNotEqual(status, 0)
        self.assertTrue(any("metadata.version" in e for e in errors), errors)

    def test_non_semver_version_is_rejected(self) -> None:
        """Quoted but non X.Y.Z versions are rejected."""
        meta = f'  version: "1.0"\n  author: "{_author_string()}"'
        status, errors = self.check_skill("test-skill", self.skill_text(meta))
        self.assertNotEqual(status, 0)
        self.assertTrue(any("metadata.version" in e for e in errors), errors)

    def test_non_string_metadata_value_is_rejected(self) -> None:
        """Metadata values must be quoted strings, except nested hermes."""
        status, errors = self.check_skill(
            "test-skill", self.skill_text(_META_IDENTITY + "\n  reviewed: true")
        )
        self.assertNotEqual(status, 0)
        self.assertTrue(any("metadata.reviewed" in e for e in errors), errors)

    def test_nested_hermes_metadata_is_accepted(self) -> None:
        """metadata.hermes is the documented nested exception."""
        meta = _META_IDENTITY + "\n  hermes:\n    tags: [test]"
        _, errors = self.check_skill("test-skill", self.skill_text(meta))
        self.assertEqual(self.skill_md_errors(errors), [])

    def test_double_hyphen_name_is_rejected(self) -> None:
        """Names with consecutive hyphens fail the spec."""
        status, errors = self.check_skill(
            "test--skill", self.skill_text(_META_IDENTITY, name="test--skill")
        )
        self.assertNotEqual(status, 0)
        self.assertTrue(any("name must be" in e for e in errors), errors)

    def test_overlong_compatibility_is_rejected(self) -> None:
        """compatibility is capped at 500 characters."""
        text = self.skill_text(_META_IDENTITY, top_extra=f"compatibility: {'x' * 501}\n")
        status, errors = self.check_skill("test-skill", text)
        self.assertNotEqual(status, 0)
        self.assertTrue(any("compatibility" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
