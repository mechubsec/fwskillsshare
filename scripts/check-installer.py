#!/usr/bin/env python3
"""Exercise installer inventory and family selection in disposable directories."""

from __future__ import annotations

import atexit
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "install.sh"
MANIFEST = ROOT / "skills" / "inventory.json"
# Retired-skill backups must never land in the real home directory.
STATE_HOME = tempfile.mkdtemp(prefix="fwskills-state-")
atexit.register(shutil.rmtree, STATE_HOME, ignore_errors=True)
os.environ["XDG_STATE_HOME"] = STATE_HOME


def load_expected_families() -> dict[str, set[str]]:
    """Load families from the authoritative inventory manifest."""
    with MANIFEST.open(encoding="utf-8") as f:
        inventory = json.load(f)
    families: dict[str, set[str]] = {}
    for skill in inventory:
        family = skill["family"]
        families.setdefault(family, set()).add(skill["name"])
    return families


EXPECTED_FAMILIES = load_expected_families()
EXPECTED_ALL = set().union(*EXPECTED_FAMILIES.values())


def run(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(INSTALLER), *args],
        cwd=ROOT,
        check=check,
        capture_output=True,
        text=True,
    )


def installed_names(directory: Path) -> set[str]:
    return {path.name for path in directory.iterdir() if path.is_dir()}


def assert_installed_artifacts(
    destination: Path,
    skill_names: set[str],
    context: str,
) -> None:
    for name in skill_names:
        required_paths = [
            Path("SKILL.md"),
            Path("references/runtime-intake.md"),
        ]
        source_ui = ROOT / "skills" / name / "agents" / "openai.yaml"
        if source_ui.is_file():
            required_paths.append(Path("agents/openai.yaml"))
        for relative_path in required_paths:
            installed_path = destination / name / relative_path
            if not installed_path.is_file():
                raise SystemExit(
                    f"{context}: missing installed {relative_path} for {name}"
                )
            source_path = ROOT / "skills" / name / relative_path
            if installed_path.read_bytes() != source_path.read_bytes():
                raise SystemExit(
                    f"{context}: content mismatch for installed "
                    f"{relative_path} for {name}"
                )


def main() -> int:
    package_names = {
        path.parent.name
        for path in (ROOT / "skills").glob("*/SKILL.md")
    }
    if EXPECTED_ALL != package_names:
        raise SystemExit(
            "package/installer expected inventory mismatch: "
            f"{sorted(EXPECTED_ALL ^ package_names)}"
        )

    # Extract RETIRED_SKILLS from install.sh and verify disjoint from current inventory
    retired_skills = set()
    with INSTALLER.open(encoding="utf-8") as f:
        in_retired_block = False
        for line in f:
            if "declare -a RETIRED_SKILLS=" in line:
                in_retired_block = True
                continue
            if in_retired_block:
                if line.strip() == ")":
                    break
                # Extract skill name from quoted string
                if '"' in line:
                    skill = line.strip().strip('",')
                    if skill:
                        retired_skills.add(skill)

    # A missing or empty array would make every retired-skill assertion below
    # vacuous: the disjoint test trivially passes and the cleanup test iterates
    # nothing. Fail loudly instead, so deleting the feature cannot look clean.
    if not retired_skills:
        raise SystemExit(
            "install.sh declares no RETIRED_SKILLS entries; the retired-skill "
            "cleanup checks below would pass without testing anything. If the "
            "list is genuinely empty, remove these checks deliberately rather "
            "than letting them go quiet."
        )

    if retired_skills & EXPECTED_ALL:
        raise SystemExit(
            f"RETIRED_SKILLS overlaps with current inventory: "
            f"{sorted(retired_skills & EXPECTED_ALL)}"
        )

    inventory = run("--list").stdout
    listed = set()
    for line in inventory.splitlines():
        if not line.startswith("  - "):
            continue
        name, *rest = line.removeprefix("  - ").split("  ")
        listed.add(name)
        frontmatter = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r'(?m)^  version: "([^"]+)"', frontmatter)
        if match is None:
            raise SystemExit(f"{name}: SKILL.md has no metadata.version")
        version = match.group(1)
        expected = version + (" draft" if version.startswith("0.") else "")
        if rest != [expected]:
            raise SystemExit(f"--list shows {rest} for {name}; expected {expected!r}")
    if listed != EXPECTED_ALL:
        raise SystemExit(f"inventory mismatch: {sorted(listed ^ EXPECTED_ALL)}")
    if listed != package_names:
        raise SystemExit(
            f"installer/package inventory mismatch: {sorted(listed ^ package_names)}"
        )

    for family, expected in EXPECTED_FAMILIES.items():
        with tempfile.TemporaryDirectory(prefix=f"fwskills-{family}-") as temp:
            destination = Path(temp)
            run("--family", family, "--dir", str(destination), "--yes", "--force")
            actual = installed_names(destination)
            if actual != expected:
                raise SystemExit(f"{family} install mismatch: {sorted(actual ^ expected)}")
            assert_installed_artifacts(
                destination,
                expected,
                f"{family} family",
            )

    for name in sorted(EXPECTED_ALL):
        with tempfile.TemporaryDirectory(
            prefix=f"fwskills-explicit-{name}-"
        ) as temp:
            destination = Path(temp)
            run("--skill", name, "--dir", str(destination), "--yes", "--force")
            actual = installed_names(destination)
            if actual != {name}:
                raise SystemExit(
                    f"explicit {name} install mismatch: "
                    f"{sorted(actual ^ {name})}"
                )
            assert_installed_artifacts(
                destination,
                {name},
                f"explicit {name}",
            )

    with tempfile.TemporaryDirectory(prefix="fwskills-unknown-family-") as temp:
        destination = Path(temp)
        unknown = run(
            "--family",
            "not-a-family",
            "--dir",
            str(destination),
            "--yes",
            check=False,
        )
        if unknown.returncode == 0 or "Unknown family" not in unknown.stderr:
            raise SystemExit("unknown installer family was not rejected")
        if any(destination.iterdir()):
            raise SystemExit("unknown installer family wrote to its destination")

    # --all -y --dir <tmp> installs all skills
    with tempfile.TemporaryDirectory(prefix="fwskills-all-") as temp:
        destination = Path(temp)
        result = run("--all", "-y", "--dir", str(destination))
        actual = installed_names(destination)
        if len(actual) != len(EXPECTED_ALL):
            raise SystemExit(
                f"--all installed {len(actual)} skills; expected {len(EXPECTED_ALL)}"
            )
        if actual != EXPECTED_ALL:
            raise SystemExit(f"--all install mismatch: {sorted(actual ^ EXPECTED_ALL)}")
        assert_installed_artifacts(
            destination,
            EXPECTED_ALL,
            "--all installation",
        )

    # Invalid --family is rejected
    with tempfile.TemporaryDirectory(prefix="fwskills-invalid-family-") as temp:
        destination = Path(temp)
        invalid_family = run(
            "--family",
            "bogus",
            "-y",
            "--dir",
            str(destination),
            check=False,
        )
        if invalid_family.returncode == 0:
            raise SystemExit("--family bogus was accepted (expected rejection)")
        if "Unknown family" not in invalid_family.stderr:
            raise SystemExit(
                f"--family bogus rejection lacked expected message; "
                f"got: {invalid_family.stderr}"
            )

    # Invalid --skill is rejected.
    #
    # --dir is mandatory here even though nothing should be written: with -y
    # and no --dir the installer targets the caller's real ~/.claude/skills,
    # and if this rejection ever regresses to leaving the selection empty the
    # non-interactive fallback installs every skill there before the
    # assertion below runs. A rejection test must not rely on the behaviour it
    # is testing to stay off the workstation. AGENTS.md: installation tests
    # must target disposable paths.
    with tempfile.TemporaryDirectory() as tmpdir:
        invalid_skill = run(
            "--skill",
            "not-a-real-skill",
            "-y",
            "--dir",
            tmpdir,
            check=False,
        )
        if list(Path(tmpdir).iterdir()):
            raise SystemExit(
                "--skill not-a-real-skill wrote into the target directory"
            )
    if invalid_skill.returncode == 0:
        raise SystemExit("--skill not-a-real-skill was accepted (expected rejection)")
    if "Unknown skill" not in invalid_skill.stderr:
        raise SystemExit(
            f"--skill rejection lacked expected message; "
            f"got: {invalid_skill.stderr}"
        )

    # --uninstall removes what --all installed
    with tempfile.TemporaryDirectory(prefix="fwskills-uninstall-") as temp:
        destination = Path(temp)
        run("--all", "-y", "--dir", str(destination))
        installed = installed_names(destination)
        if len(installed) != len(EXPECTED_ALL):
            raise SystemExit(
                f"pre-uninstall check: installed {len(installed)} skills; "
                f"expected {len(EXPECTED_ALL)}"
            )
        run("--all", "--uninstall", "-y", "--dir", str(destination))
        remaining = installed_names(destination)
        if remaining:
            raise SystemExit(
                f"--uninstall --all left {len(remaining)} skills: {sorted(remaining)}"
            )

    # Retired skills are cleaned up automatically
    with tempfile.TemporaryDirectory(prefix="fwskills-retired-cleanup-") as temp:
        destination = Path(temp)
        # Plant fake retired skill directories
        for retired_name in retired_skills:
            retired_dir = destination / retired_name
            retired_dir.mkdir(parents=True)
            (retired_dir / "SKILL.md").write_text(
                f"# {retired_name}\n\nThis is a retired skill that should be removed.\n"
            )
        # Verify planted
        planted = installed_names(destination)
        if planted != retired_skills:
            raise SystemExit(
                f"retired skill setup failed: expected {sorted(retired_skills)}, "
                f"got {sorted(planted)}"
            )
        # Run installer with --all to install current skills
        retired_run = run("--all", "-y", "--dir", str(destination))
        # A retired skill that has a successor names it, and the successor ships.
        for successor in re.findall(r"replaced by (\S+)\)", retired_run.stdout):
            if successor not in EXPECTED_ALL:
                raise SystemExit(
                    f"retired-skill successor {successor!r} is not in the inventory"
                )
        # Verify retired skills are gone and current skills are present
        final = installed_names(destination)
        remaining_retired = retired_skills & final
        if remaining_retired:
            raise SystemExit(
                f"installer did not clean up retired skills: {sorted(remaining_retired)}"
            )
        if not EXPECTED_ALL.issubset(final):
            missing = EXPECTED_ALL - final
            raise SystemExit(
                f"installer did not install all current skills after cleanup: "
                f"missing {sorted(missing)}"
            )

    families_count = len(EXPECTED_FAMILIES)
    print(
        f"OK: installer/package inventories match; installer lists and installs "
        f"{len(EXPECTED_ALL)} skills with byte-identical required artifacts across "
        f"{families_count} families and explicit selections; rejects invalid families "
        f"and skills; uninstalls correctly; cleans up {len(retired_skills)} retired skill(s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
