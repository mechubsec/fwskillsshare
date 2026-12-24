#!/usr/bin/env python3
"""Regression tests for install.sh's checksum manifest and pinned-ref checks.

Builds a disposable copy of install.sh plus one real skill under a temp
"repo" root (never the real skills/ checkout) so tests can tamper with
files and pass bogus --ref values without touching this repository.
"""

from __future__ import annotations

import os
import pty
import re
import select
import shutil
import subprocess
import tarfile
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_SH = ROOT / "install.sh"
GEN_CHECKSUMS = ROOT / "scripts" / "gen-checksums.py"
SKILL_NAME = "srx-policy"


class FakeRepoCase(unittest.TestCase):
    def _build_fake_repo(self, tmp: Path) -> Path:
        repo = tmp / "repo"
        repo.mkdir()
        installer = repo / "install.sh"
        shutil.copy2(INSTALL_SH, installer)
        installer.chmod(0o755)

        skills_dir = repo / "skills"
        skills_dir.mkdir()
        shutil.copytree(ROOT / "skills" / SKILL_NAME, skills_dir / SKILL_NAME)

        subprocess.run(
            ["python3", str(GEN_CHECKSUMS), "--skills-dir", str(skills_dir)],
            check=True,
            capture_output=True,
        )
        return repo

    def _run_install(self, repo: Path, dest: Path, *extra_args: str):
        return subprocess.run(
            ["./install.sh", "--skill", SKILL_NAME, "--dir", str(dest), "-y", *extra_args],
            cwd=repo,
            capture_output=True,
            text=True,
        )


class SupplyChainInstallTests(FakeRepoCase):
    def test_untampered_payload_installs_after_checksum_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            dest = tmp_path / "dest"

            result = self._run_install(repo, dest)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("matched the checksum manifest", result.stdout)
            self.assertTrue((dest / SKILL_NAME / "SKILL.md").is_file())

    def test_tampered_skill_file_fails_checksum_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            skill_md = repo / "skills" / SKILL_NAME / "SKILL.md"
            skill_md.write_bytes(skill_md.read_bytes() + b"\ntampered\n")
            dest = tmp_path / "dest"

            result = self._run_install(repo, dest)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("checksum mismatch", result.stderr)
            self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_missing_manifest_refuses_install(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            (repo / "skills" / "CHECKSUMS.sha256").unlink()
            dest = tmp_path / "dest"

            result = self._run_install(repo, dest)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("no checksum manifest", result.stderr)
            self.assertFalse(dest.exists() and any(dest.iterdir()))

    def _assert_refused(self, result, dest: Path, needle: str) -> None:
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(needle, result.stderr)
        self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_extra_unlisted_file_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            (repo / "skills" / SKILL_NAME / "extra.md").write_text("not in manifest\n")
            dest = tmp_path / "dest"
            self._assert_refused(self._run_install(repo, dest), dest, "do not match the manifest exactly")

    def test_empty_manifest_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            (repo / "skills" / "CHECKSUMS.sha256").write_text("")
            dest = tmp_path / "dest"
            self._assert_refused(self._run_install(repo, dest), dest, "lists no files")

    def test_dotdot_or_absolute_manifest_line_is_refused(self) -> None:
        for bad in ("../outside.md", "/etc/hostname"):
            with self.subTest(path=bad), tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                repo = self._build_fake_repo(tmp_path)
                manifest = repo / "skills" / "CHECKSUMS.sha256"
                manifest.write_text(manifest.read_text() + ("0" * 64) + "  " + bad + "\n")
                dest = tmp_path / "dest"
                self._assert_refused(self._run_install(repo, dest), dest, "absolute path or ..")

    def test_unlisted_symlink_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            (repo / "skills" / SKILL_NAME / "link.md").symlink_to("/etc/hostname")
            dest = tmp_path / "dest"
            self._assert_refused(self._run_install(repo, dest), dest, "symlink")

    def test_nested_manifest_named_file_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            (repo / "skills" / SKILL_NAME / "CHECKSUMS.sha256").write_text("sneaky\n")
            dest = tmp_path / "dest"
            self._assert_refused(self._run_install(repo, dest), dest, "do not match the manifest exactly")

    def test_moving_ref_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            dest = tmp_path / "dest"

            for moving_ref in ("main", "HEAD", "master"):
                with self.subTest(ref=moving_ref):
                    result = self._run_install(repo, dest, "--ref", moving_ref)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("moving ref", result.stderr)
                    self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_pinned_tag_ref_is_accepted_by_validation(self) -> None:
        # This only exercises argument validation: the fake repo has a local
        # skills/ directory, so find_skills_source() never reaches the
        # network. A real download is covered by manual verification against
        # GitHub, not by this offline test suite.
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            dest = tmp_path / "dest"

            result = self._run_install(repo, dest, "--ref", "v1.7.0")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((dest / SKILL_NAME / "SKILL.md").is_file())

    def test_require_signature_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._build_fake_repo(tmp_path)
            dest = tmp_path / "dest"

            env_result = subprocess.run(
                ["./install.sh", "--skill", SKILL_NAME, "--dir", str(dest), "-y"],
                cwd=repo,
                capture_output=True,
                text=True,
                env={**os.environ, "FWSKILLS_REQUIRE_SIGNATURE": "1"},
            )

            self.assertNotEqual(env_result.returncode, 0)
            self.assertIn("signature verification is not implemented", env_result.stderr)
            self.assertFalse(dest.exists() and any(dest.iterdir()))


class InstallerSafetyTests(FakeRepoCase):
    """Selection, temp-dir, overwrite and --list behaviour of install.sh."""

    _repo = FakeRepoCase._build_fake_repo

    def _assert_usage_error(self, result, dest: Path) -> None:
        self.assertNotEqual(result.returncode, 0, result.stdout)
        for form in ("--family NAME", "--skill NAME", "--all"):
            self.assertIn(form, result.stderr)
        self.assertFalse(dest.exists() and any(dest.iterdir()))

    def test_no_tty_refuses_to_install_everything(self) -> None:
        for extra in ((), ("--uninstall",)):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                repo = self._repo(tmp_path)
                dest = tmp_path / "dest"
                dest.mkdir()
                # New session: /dev/tty is permitted but cannot be opened.
                result = subprocess.run(
                    ["./install.sh", "--dir", str(dest), *extra],
                    cwd=repo, capture_output=True, text=True, timeout=30,
                    stdin=subprocess.DEVNULL, start_new_session=True,
                )
                self._assert_usage_error(result, dest)

    def test_three_invalid_menu_entries_refuse_to_install_everything(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._repo(tmp_path)
            dest = tmp_path / "dest"
            dest.mkdir()
            err_r, err_w = os.pipe()
            pid, fd = pty.fork()
            if pid == 0:
                os.dup2(err_w, 2)
                os.chdir(repo)
                os.execv("./install.sh", ["./install.sh", "--dir", str(dest)])
            os.close(err_w)
            for _ in range(3):
                time.sleep(0.3)
                os.write(fd, b"bogus\n")
            deadline = time.time() + 20
            status = None
            while time.time() < deadline:
                done, status = os.waitpid(pid, os.WNOHANG)
                if done:
                    break
                try:
                    select.select([fd], [], [], 0.1)
                    os.read(fd, 65536)
                except OSError:
                    pass
            else:
                os.kill(pid, 9)
                self.fail("installer did not exit after three invalid entries")
            stderr = os.read(err_r, 65536).decode()
            self.assertNotEqual(status, 0)
            for form in ("--family NAME", "--skill NAME", "--all"):
                self.assertIn(form, stderr)
            self.assertFalse(any(dest.iterdir()))

    def _stubbed_download(self, tmp: Path, succeed: bool):
        repo = self._repo(tmp)
        shutil.rmtree(repo / "skills")  # force the download path
        stubs = tmp / "stubs"
        stubs.mkdir()
        tarball = tmp / "payload.tgz"
        if succeed:
            (tmp / "built").mkdir()
            built = self._repo(tmp / "built")
            with tarfile.open(tarball, "w:gz") as tar:
                tar.add(built / "skills", arcname="fwskillsshare-1.7.0/skills")
        (stubs / "curl").write_text(
            f"#!/bin/sh\n{'cat ' + str(tarball) if succeed else 'exit 22'}\n")
        (stubs / "git").write_text("#!/bin/sh\nexit 1\n")
        for stub in stubs.iterdir():
            stub.chmod(0o755)
        scratch = tmp / "scratch"
        scratch.mkdir()
        dest = tmp / "dest"
        result = subprocess.run(
            ["./install.sh", "--skill", SKILL_NAME, "--dir", str(dest), "-y", "--ref", "v1.7.0"],
            cwd=repo, capture_output=True, text=True, timeout=60,
            env={**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}", "TMPDIR": str(scratch)},
        )
        return result, scratch, dest

    def test_downloaded_source_temp_dir_is_removed(self) -> None:
        for succeed in (True, False):
            with self.subTest(succeed=succeed), tempfile.TemporaryDirectory() as tmp:
                result, scratch, dest = self._stubbed_download(Path(tmp), succeed)
                self.assertEqual(result.returncode == 0, succeed, result.stderr)
                if succeed:
                    self.assertTrue((dest / SKILL_NAME / "SKILL.md").is_file())
                self.assertEqual(list(scratch.iterdir()), [])

    def _snapshot(self, root: Path) -> dict:
        return {str(p.relative_to(root)): p.read_bytes() if p.is_file() else None
                for p in sorted(root.rglob("*"))}

    def test_failed_copy_keeps_old_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._repo(tmp_path)
            dest = tmp_path / "dest"
            old = dest / SKILL_NAME
            (old / "references").mkdir(parents=True)
            (old / "SKILL.md").write_text("old skill\n")
            (old / "references" / "x.md").write_text("old ref\n")
            before = self._snapshot(dest)
            stubs = tmp_path / "stubs"
            stubs.mkdir()
            (stubs / "cp").write_text(
                '#!/bin/sh\nfor last; do :; done\nmkdir -p "$last"\n'
                'echo partial > "$last/partial"\nexit 1\n')
            (stubs / "cp").chmod(0o755)
            result = subprocess.run(
                ["./install.sh", "--skill", SKILL_NAME, "--dir", str(dest), "-y", "--force"],
                cwd=repo, capture_output=True, text=True, timeout=60,
                env={**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}"},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(self._snapshot(dest), before)

    def test_failed_swap_and_restore_keeps_the_backup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._repo(tmp_path)
            dest = tmp_path / "dest"
            old = dest / SKILL_NAME
            old.mkdir(parents=True)
            (old / "SKILL.md").write_text("old skill\n")
            stubs = tmp_path / "stubs"
            stubs.mkdir()
            # Moving aside works; every move onto the destination fails.
            (stubs / "mv").write_text(
                f'#!/bin/sh\n[ "$2" = "{old}" ] && exit 1\nexec {shutil.which("mv")} "$@"\n')
            (stubs / "mv").chmod(0o755)
            result = subprocess.run(
                ["./install.sh", "--skill", SKILL_NAME, "--dir", str(dest), "-y", "--force"],
                cwd=repo, capture_output=True, text=True, timeout=60,
                env={**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}"},
            )
            self.assertNotEqual(result.returncode, 0)
            kept = [path.read_text() for path in dest.glob(".fwskills-old.*/*/SKILL.md")]
            self.assertEqual(kept, ["old skill\n"])
            self.assertIn("previous version kept in", result.stdout)

    def test_force_reinstall_replaces_symlink_not_its_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = self._repo(tmp_path)
            dest = tmp_path / "dest"
            dest.mkdir()
            precious = tmp_path / "precious"
            precious.mkdir()
            (precious / "keep.txt").write_text("keep\n")
            (dest / SKILL_NAME).symlink_to(precious)
            result = self._run_install(repo, dest, "--force")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((dest / SKILL_NAME).is_symlink())
            self.assertTrue((dest / SKILL_NAME / "SKILL.md").is_file())
            self.assertEqual((precious / "keep.txt").read_text(), "keep\n")
            self.assertEqual(sorted(p.name for p in precious.iterdir()), ["keep.txt"])
            self.assertEqual([p.name for p in dest.iterdir()], [SKILL_NAME])

    def test_list_shows_version_draft_and_family_descriptions(self) -> None:
        out = subprocess.run([str(INSTALL_SH), "--list"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout
        self.assertRegex(out, r"(?m)^\S*Parsers \(\d+\): normalize vendor configs into the shared schema")
        self.assertIn("Junos design, configuration and troubleshooting playbooks", out)
        self.assertIn("audit, convert and diff parsed configs (needs parsers)", out)
        self.assertIn("map firewall evidence to control frameworks (needs parsers)", out)
        self.assertIn("install firewalls and managers on hypervisors", out)
        text = (ROOT / "skills" / "srx-ips" / "SKILL.md").read_text()
        version = re.search(r'(?m)^  version: "([^"]+)"', text).group(1)
        draft = " draft" if version.startswith("0.") else ""
        self.assertIn(f"\n  - srx-ips  {version}{draft}\n", out)

    def test_list_without_local_skills_prints_bare_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copy2(INSTALL_SH, repo / "install.sh")
            out = subprocess.run(["./install.sh", "--list"], cwd=repo, capture_output=True,
                                 text=True, check=True).stdout
            self.assertIn("\n  - srx-ips\n", out)

    def test_help_example_uses_target_all(self) -> None:
        out = subprocess.run([str(INSTALL_SH), "--help"], capture_output=True, text=True,
                             check=True).stdout
        self.assertNotIn("--target both --force", out)
        self.assertIn("--family srx --target all --force", out)


if __name__ == "__main__":
    unittest.main()
