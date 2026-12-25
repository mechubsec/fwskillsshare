# ngfw-compliance — merge of six compliance skills

**Date:** 2026-12-24
**Skill:** `ngfw-compliance` 1.0.0, replacing the six per-framework compliance skills
**Model under test:** Claude Sonnet 5.6. No device was contacted.

## Stage 1: content review

An independent reviewer (a fresh Claude session that did not write the change)
compared the six old skills with the merged one, file by file. This was not a
Codex review, which earlier rounds in QUALITY.md used.

- No technical fact was lost and the merge introduced no control-ID error.
- It found ID errors inherited from the old skills, now corrected: A.5.12 listed
  under information access restriction; and, in the evals, CIS 5.1 for access
  control, 8.2/8.3 for log centralization (that is 8.9, IG2), A.8.7 as
  vulnerability management, and A.8.20 for segregation (that is A.8.22).
- Control IDs were checked from the reviewer's knowledge, not against the
  published standards. The corrected CIS and ISO IDs were also checked by web search.
- The CMMC and HIPAA status notes were rechecked against secondary sources only.
  Government pages could not be read, and the CMMC guide says to confirm.

A second reviewer covered the installer and validators. Nineteen mutations of the
intake catalogs were each caught by at least one check. One finding was fixed: the
installer deleted a retired skill before its replacement was in place.

## Stage 2: application tests

Each prompt ran in a fresh, unattended `claude -p` session with only this
repository's skills installed and only the Skill, Read, Glob and Grep tools. No
prompt names a skill.

**Discovery:** 20 eval scenarios plus 6 prompts using only framework vocabulary
(QSA, OCR, CUI, IG2, Statement of Applicability, Type II). All 26 loaded the
expected skill: `ngfw-compliance` for 25, `srx-disa-stig-compliance` for the STIG
prompt. No session read the directory of a framework it was not asked about.

**Answers, first round:** 8 of 20 passed strict grading. The main gap was refusing
a verdict without saying what a firewall configuration cannot show. SKILL.md gained
a table of who assesses each framework and what is not visible in a configuration.

**Answers, old against new:** scenarios 1 to 18, one run each, graded side by side
by a session that was not told which set was which.

| | Scenarios passed | Criteria missed |
|---|---:|---:|
| Six old skills | 10 / 18 | 13 |
| `ngfw-compliance` | 15 / 18 | 3 |

Scenarios 19 and 20 passed in a separate grading.

**The three misses:** scenario 4 omitted the integrity safeguard, scenario 6 did
not recommend an assessor, and scenario 12 did not point to
`firewall-best-practices-audit`. After a wording fix for scenario 6, each ran three
more times, checked by text search rather than a full grading: 4 and 6 now
include the missing content in all three runs. **Scenario 12 still misses it.**

## Limits

- One run per scenario in the main comparison, one model, graded by a model.
- The skill was improved after the first round on the same scenarios, so the
  comparison favours it. The six vocabulary prompts were not used for tuning.
- Small wording edits to the table followed the graded run.
- "Loads control-mapping.md" criteria were checked from transcripts, not graded.
