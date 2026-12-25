---
name: ngfw-compliance
description: Map firewall controls, evidence, and gaps to six compliance frameworks, namely PCI DSS v4.0.1 (CDE scope, segmentation, Requirement 1, six-month rule review, QSA, ROC, SAQ), HIPAA Security Rule (ePHI, 45 CFR 164.312, transmission security, BAA, OCR, “HIPPA”), CMMC Level 2 and NIST SP 800-171 (CUI boundary, SSP, POA&M, C3PAO, DFARS 252.204-7012, 3.1.1, 3.13.1), CIS Controls v8/v8.1 (IG1-IG3, safeguards 4.2, 13.3), ISO/IEC 27001:2022 and ISO 27002 (ISMS scope, Annex A.8.20-A.8.23, SoA), SOC 2 Trust Services Criteria (Type I or II, CC6.1, CC6.6, CC7.2, CC8.1, operating-effectiveness samples). Use when assessing logging, access, vendor or supplier access, change or incident evidence, audits, or corrective actions. Parse raw configs first. Not an NGFW certification; compliance is assessed for the environment. Excludes CIS Benchmarks and DISA STIG (use srx-disa-stig-compliance).
license: MIT
metadata:
  version: "1.0.0"
  author: "fastrevmd-lab, Claude, GPT"
  hermes:
    tags: [pci-dss, compliance, firewall, ngfw, network-security-controls, cde, segmentation, audit, evidence, ids, ips, waf, logging, hipaa, ephi, security-rule, access-control, transmission-security, cmmc, nist-800-171, cui, boundary-protection, remote-access, cis-controls, cis-v8, safeguards, network-infrastructure, incident-response, iso27001, iso-27001-2022, isms, annex-a, network-security, soc2, trust-services-criteria, logical-access, system-operations, change-management, availability, confidentiality]
    related_skills: [srx-policy, srx-nat, parsing-srx-configs, parsing-palo-configs, parsing-fortinet-configs, parsing-cisco-configs, firewall-best-practices-audit, srx-disa-stig-compliance]
---

# NGFW Compliance Mapping

## Contents

- [Overview](#overview)
- [Runtime intake](#runtime-intake)
- [Scope and routing](#scope-and-routing)
- [Framework routing table](#framework-routing-table)
- [Workflow](#workflow)
- [Evidence handling](#evidence-handling)
- [Output templates](#output-templates)
- [Common pitfalls](#common-pitfalls)
- [Verification checklist](#verification-checklist)

## Overview

Use this skill to map firewall and NGFW configuration, evidence, and gaps to one or more of six compliance frameworks: PCI DSS, HIPAA Security Rule, CMMC / NIST SP 800-171, CIS Controls, ISO/IEC 27001, and SOC 2. Only the framework-specific material for the requested framework is loaded; the workflow, evidence rules, and checks below are shared.

**An NGFW is not compliant by itself.** Compliance is assessed for the entity or organization, its in-scope environment, processes, people, evidence, and (where the framework allows) compensating or customized controls. A firewall is one technical control and evidence source. Never say a product is "PCI compliant", "HIPAA compliant", "CMMC compliant", "CIS compliant", "ISO 27001 compliant", or "SOC 2 compliant"; say it can support the framework's controls when configured, operated, reviewed, and evidenced as part of the whole program, and defer final determination to the framework's assessor.

Treat all output as research and assessment guidance, not legal advice and not an assessor, auditor, or certification-body determination.

## Runtime intake

Before starting the workflow, inspect the request, supplied artifacts, and
available approved read-only evidence. If unresolved facts could materially
change safety, scope, correctness, confidence, or the requested output, read
`references/runtime-intake.md`.

For each unresolved material fact whose catalog condition is true, invoke Claude `AskUserQuestion` or Codex `request_user_input` before continuing or issuing an open-ended request.
Ask at most three single-select catalog questions per round. After each response, ask another round whenever any unresolved material catalog condition remains true; continue only when none remain. Do not repeat answered questions or show the full catalog.
Without a native tool, present each selected catalog question with its 2-3 labeled choices and a free-text `Other` path in concise plain text; do not substitute a generic checklist.
If no user can answer (headless, scheduled or background run), do not ask: take the most conservative option for each unresolved condition, and list each choice as an assumption at the top of the output.

Never request secrets or unredacted customer data. Treat intake answers as task
context, not approval for a live change; obtain separate explicit approval
before configuration, commit, upgrade, reboot, delete, or failover actions.

## Scope and routing

Parse raw configurations with the matching `parsing-*` skill first. Use this skill when findings must map to the requirements, controls, or criteria of one of the six frameworks below, or to the evidence an assessor expects; use `firewall-best-practices-audit` for framework-neutral hygiene. Keep CIS Controls distinct from product-specific CIS Benchmarks (not covered here). For rule-level DISA STIG assessment of Juniper SRX, use `srx-disa-stig-compliance` instead of this skill.

## Framework routing table

Identify the framework(s) from the request. If none is named, ask the `ngfw_framework` intake question. Load only the files for the framework(s) requested; each row's files are under `references/<directory>/`.

| Framework (edition) | Directory | Typical identifiers and triggers | Intake ids |
|---|---|---|---|
| PCI DSS v4.0.1 | `references/pci-dss/` | CDE scope, segmentation, Requirement 1, six-month rule review, QSA, ROC, SAQ | `pci_*` |
| HIPAA Security Rule | `references/hipaa/` | ePHI, 45 CFR 164.312, BAA or vendor access, OCR, "HIPPA" | `hipaa_*` |
| CMMC Level 2 / NIST SP 800-171 | `references/cmmc-800-171/` | CUI boundary, SSP, POA&M, C3PAO, DFARS 252.204-7012, 3.1.1, 3.13.1 | `cmmc_*` |
| CIS Controls v8/v8.1 | `references/cis-controls/` | IG1/IG2/IG3, safeguard IDs such as 4.2 and 13.3 | `cis_*` |
| ISO/IEC 27001:2022 and ISO 27002 | `references/iso-27001/` | ISMS scope, Annex A.8.20-A.8.23, Statement of Applicability, corrective actions | `iso_*` |
| SOC 2 Trust Services Criteria | `references/soc-2/` | Type I or II, CC6.1, CC6.6, CC7.2, CC8.1, operating-effectiveness samples | `soc2_*` |

Each framework directory holds the same four files; load them as needed:

- `framework-guide.md` — baseline interpretation, scope rules, NGFW feature expectations, framework-specific output templates, pitfalls, and verification checklist. Read this first.
- `control-mapping.md` — first-pass mapping of NGFW controls to the framework's requirements. Verify exact wording against the source standard.
- `assessment-workflow.md` — step-by-step assessment workflow, config evidence markers, and the evidence request checklist.
- `source-index.md` — the sources behind the framework material.

Directory-by-directory paths: `references/pci-dss/framework-guide.md`, `references/hipaa/framework-guide.md`, `references/cmmc-800-171/framework-guide.md`, `references/cis-controls/framework-guide.md`, `references/iso-27001/framework-guide.md`, `references/soc-2/framework-guide.md`.

Multi-framework requests (for example PCI DSS and SOC 2 from the same evidence): collect the evidence inventory once, then load each framework's files and map every finding to each framework separately. Never merge or substitute requirement IDs across frameworks, never reuse one framework's version, scope, or period assumptions for another, and report gaps per framework.

## Workflow

1. Identify the framework(s), edition or version, and assessment purpose; resolve missing facts through runtime intake.
2. Establish the framework's scope boundary (CDE, ePHI, CUI, ISMS, system and period, firewall estate) before judging any rule; see the framework guide.
3. Parse raw configurations with the matching `parsing-*` skill and take the normalized output as input.
4. Load the framework's `framework-guide.md`, then `control-mapping.md` and `assessment-workflow.md` as the task needs.
5. Map firewall controls and evidence to the framework's own requirement, control, safeguard, or criteria IDs; mark what cannot be shown from configuration alone (policies, scans, reviews, tickets, logs, interviews, samples).
6. Report each finding with evidence, risk, recommendation, and assessor note; list open gaps and assumptions.
7. Label assumptions and defer the final determination to the framework's assessor, auditor, or authority.

## Evidence handling

- Work from supplied artifacts and approved read-only evidence; never request secrets or unredacted customer data, and never put cardholder data, ePHI, CUI, credentials, or incident detail in rule descriptions, tags, or comments.
- Cite evidence IDs, dates, versions, and sample periods for every conclusion; keep detailed justification in the ticket or evidence repository and put only concise evidence markers in firewall descriptions.
- Intake answers are task context, not approval for a live change. Obtain separate explicit approval before any configuration, commit, upgrade, reboot, delete, or failover; this skill drafts and assesses, it does not change devices.
- Distinguish what the configuration proves from what needs procedural, organizational, or third-party evidence, including service-provider and shared-responsibility boundaries.

## Output templates

Use the framework guide's templates (Short Assessment Summary, Firewall Finding, Evidence Marker Recommendation; the PCI guide also has an Assessor-Ready Summary Format and the CMMC guide an SSP / Evidence Narrative). Every finding carries these fields:

```text
Finding: <short title>
<Framework> mapping: <requirement, control, safeguard, or criteria IDs>
Evidence: <rule, object, log, ticket, or document IDs with dates>
Risk: <what the gap allows>
Recommendation: <specific, change-controlled remediation>
Assessor note: <what the assessor or auditor must still validate>
```

## Common pitfalls

1. **Saying a product or an NGFW is compliant** with any framework; say it supports specific controls.
2. **Starting with firewall rules before establishing the framework's scope boundary** and data flows.
3. **Mixing frameworks or versions**: PCI DSS v4.0.1, CIS Controls v8 versus v8.1, NIST SP 800-171 revisions, and ISO 27001 editions are not interchangeable; confirm the one in force.
4. **Treating segmentation, tags, zones, or "internal" labels as scope reduction** without framework-accepted evidence.
5. **Producing conclusions without evidence IDs, dates, and open gaps**, or from configuration alone when the control is procedural.
6. **Putting sensitive data in rule descriptions or markers.**
7. **Ignoring NAT, management-plane controls, cloud and third-party paths, and service-provider boundaries.**
8. **Confusing CIS Controls with product-specific CIS Benchmarks**, or SRX rule-level DISA STIG assessment with these frameworks.

The framework guide lists further pitfalls specific to that framework; read them before reporting.

## Verification checklist

Before finalizing any answer:

- [ ] Name the framework and its edition or version; default only to the edition stated in the routing table when current.
- [ ] State that compliance applies to the entity or environment, not to the NGFW alone.
- [ ] Identify the framework's scope boundary and the assessment purpose or period.
- [ ] Map claims only to that framework's own IDs; report multi-framework gaps separately.
- [ ] Distinguish configuration evidence from procedural, organizational, and third-party evidence.
- [ ] Cite evidence IDs and dates; keep sensitive data out of descriptions and markers.
- [ ] Label assumptions and defer the final determination to the assessor, auditor, or authority.
- [ ] Work through the verification checklist in the framework guide.

Sources: see `references/pci-dss/source-index.md`, `references/hipaa/source-index.md`, `references/cmmc-800-171/source-index.md`, `references/cis-controls/source-index.md`, `references/iso-27001/source-index.md`, and `references/soc-2/source-index.md`.
