# Design: repository operations improvements

Status: approved 2026-12-24.
Date: 2026-12-24. Audited at `5fe1d97` (`main`), latest release v1.16.1.
Author: fastrevmd-lab, Claude.

## Purpose

The structural checks are strong: `just lint`, `just test`, `just shell` and
`just security` all pass, and there are no open code-scanning, Dependabot or
secret-scanning alerts. The problems are in what those checks do not cover:
release state, rules that exist only in prose, and whether a skill makes an
agent produce correct output.

This is an umbrella spec. Each work package (WP) is its own PR or short series.

## Findings

| # | Finding | Evidence |
|---|---|---|
| F1 | `main` cannot be published downstream | `scripts/publish-jnpr.py --out <tmp>` fails its de-branding gate on the `firewallintentconverter` link in the README (added in #158). No CI job runs the gate. |
| F2 | All 38 skills changed since v1.16.1 with no version bump | #157 and #159. v1.12.0 through v1.16.1 had no misses. Two different contents now share each version number. |
| F3 | README shows wrong versions for two skills | `srx-initial-setup` 1.4.3 (is 1.4.4), `srx-ips` 0.1.8 (is 0.1.9). Nothing checks the column. |
| F4 | `srx-advpn` probably ships invalid syntax | `certificate trusted-ca LAB-CA` (SKILL.md:194). The Junos API catalog has only `ca-index` (integer), `ca-profile <name>`, `trusted-ca-group <name>` and `use-all`. Settled after the audit: a commit check on vSRX 26.2R1.7 rejects it (`Invalid numeric value`) and parses the `ca-profile` form. |
| F5 | Merge and release rules are not enforced by GitHub | No branch protection or ruleset. CONTRIBUTING says there is no direct-push path. Tags can be moved; v1.16.1 is lightweight, while 16 of the 19 tags are annotated. |
| F6 | Review is claimed but not recorded | 58 of the last 60 merged PRs have no GitHub review; 32 merged within 15 minutes of opening. |
| F7 | Behavior is not regression-tested | Every skill has an eval file, but evals are manual, and no systematic record of results was found. |
| F8 | The nightly lab check gives no usable signal | About 3 of 10 pass, most nights for six weeks. It tests the installed release rather than `main`, covers 10 of 19 SRX skills, and reports skill, model and validator faults alike as "fail". |
| F9 | Skill discovery is over budget | Descriptions total 15,060 characters against a 12,000 soft limit. In the Claude Code session that ran this audit, six compliance skills were listed with no description, although their frontmatter has one. |
| F10 | More than half the tooling validates one questionnaire | Runtime-intake checks and tests are 8,192 of 15,361 script lines, including a hand-written Markdown parser. |
| F11 | Installer defects | See WP4. The temp-directory leak was reproduced. |
| F12 | A security guide is wrong | `guides/before-you-install.md` says two deployment skills ship Python helpers. None do. Also in issue #160. |
| F13 | Public docs name real lab devices | `TODO.md`, `QUALITY.md`, `docs/skill-tests/` and some skills carry device hostnames, one with licence state and software version. CONTRIBUTING forbids real hostnames. No credentials found. |

## Goals

1. `main` is always releasable, upstream and downstream.
2. Every rule in CONTRIBUTING is enforced, or reworded to match practice.
3. A failing behavior test identifies whether the skill is at fault.
4. Fewer, better-described skills reach the agent's context.

## Non-goals

- New skills. `firewall-policy-path` stays in `TODO.md`.
- Scripts inside skill packages.
- Automated changes to real devices.
- Rewriting git history for F13.

## Decision: do not split deployment skills into a new repository

**Keep them here and sharpen the family that already exists.** The
`deployment` family has four skills and installs alone with
`./install.sh --family deployment`, so a separate set already exists for users.

Why not a new repository:

- It duplicates the installer, checksum manifest, validators, CI, release
  process and downstream mirror for four or five skills.
- It cuts hand-offs. `vsrx-kvm-deploy` names thirteen other skills here, and
  `srx-initial-setup` and `srx-policy` point back at deployment skills.
- It saves little context: 1,950 of 15,060 description characters.

What is wrong today is the boundary. `srx-chassis-cluster-proxmox` builds
hypervisor guests but sits in `srx`.

**Membership rule:** a skill is `deployment` if its main output is a running
guest, container or appliance on a host. Skills that configure Junos on nodes
that already exist, such as `srx-mnha-builder`, stay in `srx`.

**Reconsider a split when any one of these is true:**

- Deployment skills need to ship code (Terraform, Ansible, helper scripts).
  This is the strongest reason, because this repository bans it.
- The family passes ten skills, or most of it is not firewall-related.
- It gets its own maintainer or release cadence.

## Work packages

### WP1. Make `main` releasable (first)

- Add the `mechubsec/firewallintentconverter` slug to `PROVENANCE_OK` in
  `publish-jnpr.py`, as was done for `rustjunosmcp`.
- Run a non-activating commit check of the `trusted-ca` forms on a lab vSRX,
  then correct `srx-advpn` to match the result.
- Bump the patch version of all 38 skills once. Correct every README version.
- Fix F12, the other items in #160, and the stale counts in `QUALITY.md`
  ("eight skills") and `TODO.md` ("26/34").
- Release as v1.16.2 with an annotated tag, then sync downstream.

**Done when:** the publish dry run exits 0, #160 is closed, and both
repositories carry the v1.16.2 tag.

### WP2. Put the missed rules in CI

- **Version bump check.** Compare each `skills/<name>/` with the latest
  reachable `v*` tag. Fail if content differs and the version is not higher.
  New skills pass.
- **README version check.** Extend `check-catalog-counts.py` to compare the
  version and `draft` label in each README row with the skill's frontmatter.
- **Publish dry run** on every PR.
- **`test-installer.py`** in CI. It runs only under `just e2e` today.

The version and publish checks belong in the upstream workflow only, and must
not break `just lint` in the published copy.

**Done when:** each check has a test that fails on the original defect:
replaying #157, the two stale README rows, and the #158 link.

### WP3. Enforce the rules on GitHub

Settings changes, applied by a maintainer:

- Ruleset on `main`: PR required; `skills-validate`, `security` and CodeQL
  required; force push and deletion blocked. Required approvals: 0, because a
  higher number would block a sole active maintainer.
- Ruleset on `v*` tags: no update, no deletion. Turn on immutable releases.
- Require SHA-pinned actions. Add `.github/dependabot.yml` for
  `github-actions`, so the pins get updates.
- Confirm that all four accounts with write or admin access still need it.

Repository change: reword CONTRIBUTING's review section to match practice, and
add a "Review evidence" field to the PR template (reviewer or tool, commit,
verdict).

**Done when:** a direct push to `main` and a tag move are both rejected.

### WP4. Fix the installer

- **Unexpected install-all.** Three invalid menu entries, or no readable TTY,
  currently install every skill. Exit non-zero and print the `--family` and
  `--skill` forms instead. Explicit `--all` and `-y` keep working.
- **Temp directory leak.** `find_skills_source` runs in a command substitution,
  so the parent's cleanup trap never sees `TEMP_DIR`. Create it in the parent.
- **Unsafe overwrite.** `--force` deletes the old skill before copying the new
  one, so a failed copy loses both. Copy to a sibling directory, then swap.
- **`--list`** prints version, draft flag and a one-line family description.

**Done when:** `test-installer.py` covers all four, including a forced copy
failure that leaves the old skill intact.

### WP5. Make behavior tests mean something

In this repository:

- A release needs a recorded eval run for every skill whose device steps or
  verdict logic changed (narrowed by the owner on 2027-01-01). Record skill,
  scenario, model, with/without skill, and pass/fail in
  `docs/skill-tests/evals/<version>.md`.
- WP1 is exempt, so the current breakage is not held up.

In the nightly lab check, which lives in another repository:

- Test a checkout of `main`, and record the commit.
- Give each failure one class: `skill`, `model`, `task`, `validator` or
  `infrastructure`. Only `skill` counts against this repository.
- Run each task three times, plus once without the skill.
- Add tasks for the uncovered SRX skills that can be commit-checked.

Known validator fault to report to `rustjunosmcp`: its catalog check refuses
valid CLI because it compares against YANG node names. For example it refuses
`route-distinguisher 65000:100` because the schema node is
`route-distinguisher rd-type`, and `rule <name> match destination-address`
because the node is `dest-nat-rule-match`.

**Done when:** one nightly report names a commit and a class for every failure.

### WP6. Consolidate six compliance skills into one

Merge the PCI, HIPAA, CMMC, CIS, ISO 27001 and SOC 2 skills into
`ngfw-compliance`. They share the same ten sections and the same four reference
files, and about a third to two-fifths of each SKILL.md also appears in at
least three of the others. Framework content moves to
`references/<framework>/`, loaded on demand.

- `srx-disa-stig-compliance` stays separate: it assesses individual rules on
  one vendor.
- The description must name all six frameworks and their main identifiers
  within 1,024 characters.
- Add the six names to `RETIRED_SKILLS`. The installer deletes retired skills
  on every run, whatever was selected, so it must also print the successor and
  the command to install it.
- The compliance warning must survive in the merged skill, the README and the
  guides.

This removes five entries but only about 700 characters, so it does not reach
12,000 alone. Make family installs the first example in the Quickstart, and
keep `--all` as an option.

**Done when:** trigger tests load the merged skill for a prompt from each
framework, and all scenarios from the six old eval files pass.

### WP7. Shrink the runtime-intake validator

The intake section is fixed text, so compare it byte for byte with the
template and validate the JSON catalog against its rules. Delete the Markdown
parser. Move the approved safe defaults out of the July plan document, which
`check-runtime-intake-safety.py` parses today, into a data file.

**Done when:** the four files total under 2,000 lines, and every
safety-relevant mutation in the current tests still fails the check. List any
parser-only tests dropped in the PR.

### WP8. Deployment family and lab names

- Move `srx-chassis-cluster-proxmox` to `deployment` in `inventory.json`,
  regenerate the installer arrays, and update the README, `QUALITY.md` and
  `SKILLS.md`. Its name does not change. Note in the changelog that
  `--family srx` no longer includes it.
- Record the membership rule in CONTRIBUTING.
- Replace real lab hostnames in tracked files with role names such as
  `lab-vsrx-1`. Do not add a denylist of the real names, which would republish
  them.

## Order

| Step | Work | Depends on |
|---|---|---|
| 1 | WP1 | none |
| 2 | WP2, WP3 | WP1, or CI starts red |
| 3 | WP4, WP8 | WP2 |
| 4 | WP5 | WP2 |
| 5 | WP6 | WP4 and WP5: needs successor messages and evals |
| 6 | WP7 | WP2 |

## Considered and rejected

- **Release signing now.** The installer has a stub that fails closed, and the
  checksum manifest proves integrity, not origin. Protected tags and immutable
  releases (WP3) remove most of the risk first. Revisit after that.
- **Merging the VPN skills.** They cover different designs and are already
  long. Merge only if trigger tests show that agents confuse them.
- **A risk field in `inventory.json`.** Nothing would read it.

## Open questions for the maintainer

1. Should the downstream README link to `firewallintentconverter`, or should
   the publish script drop that sentence? Default: keep the link.
2. Is retiring six skill names acceptable, given that existing installs lose
   them on the next installer run? Default: yes, with the successor message.
3. Which model is the reference for release evals? Default: the current Claude
   Sonnet, with the nightly local model as a second reading.

## Audit limits

- Skill content was not reviewed line by line for vendor accuracy. F4 came from
  the nightly failures, so similar errors may exist elsewhere.
- No device was contacted, and no GitHub setting was changed.
- F9 was seen in one session with many other skills installed. Dropping
  descriptions to fit a budget is the likely cause, not a confirmed one.
