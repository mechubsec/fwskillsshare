# Runtime Intake

## Contents

- [When to ask](#when-to-ask)
- [Tool adaptation](#tool-adaptation)
- [Question catalog](#question-catalog)

## When to ask

Use this catalog only after inspecting the request and evidence. Ask an entry
when its `ask_when` condition is true and the answer would materially affect
the result. Skip answered or irrelevant entries. Prioritize safety, scope,
platform or framework basis, evidence quality, then output preference.

This catalog serves six frameworks. When the framework is absent, ask
`ngfw_framework` first. Then ask only entries whose ids carry the prefix of a
selected framework (`pci_`, `hipaa_`, `cmmc_`, `cis_`, `iso_`, `soc2_`) and
skip every other framework's entries. With several frameworks selected, the
three-question round limit still applies.

## Tool adaptation

- Claude: select at most three neutral entries, project each to only `question`,
  `header`, and `options`, then add `multiSelect: false`; do not send `id` or
  `ask_when`.
- Codex: select at most three neutral entries and project each to only `id`,
  `header`, `question`, and `options`; do not send `ask_when` or `multiSelect`.
- Fallback: ask the same questions in concise plain text with a free-text
  `Other` path.
- Never request secrets.

## Question catalog

```json
{
  "questions": [
    {
      "id": "ngfw_framework",
      "ask_when": "The compliance framework is absent.",
      "header": "Framework",
      "question": "Which compliance framework should this assessment use?",
      "options": [
        {
          "label": "Confirm framework first (Recommended)",
          "description": "Confirm the governing framework before loading any framework material."
        },
        {
          "label": "Use supplied single framework",
          "description": "Assess against the one exact framework supplied through Other."
        },
        {
          "label": "Use supplied multiple frameworks",
          "description": "Assess against each exact framework supplied through Other without merging their requirements."
        }
      ]
    },
    {
      "id": "pci_version",
      "ask_when": "The governing PCI version is absent.",
      "header": "PCI Version",
      "question": "How should an unspecified PCI DSS version be resolved?",
      "options": [
        {
          "label": "Confirm version first (Recommended)",
          "description": "Confirm the governing PCI DSS version before mapping requirements."
        },
        {
          "label": "Use supplied PCI DSS 4.0.1",
          "description": "Assess against the supplied PCI DSS 4.0.1 requirements."
        },
        {
          "label": "Use supplied other version",
          "description": "Assess against the other version supplied through Other."
        }
      ]
    },
    {
      "id": "pci_overlay",
      "ask_when": "Applicable QSA or customer overlays are unclear.",
      "header": "Overlay",
      "question": "How should an unspecified assessment overlay be handled?",
      "options": [
        {
          "label": "Inventory overlays first (Recommended)",
          "description": "Confirm applicable QSA and customer requirements before adding interpretations."
        },
        {
          "label": "Use supplied overlay",
          "description": "Apply the complete supplied QSA or customer overlay."
        },
        {
          "label": "Standard only",
          "description": "Use the selected PCI DSS version without an additive assessment overlay."
        }
      ]
    },
    {
      "id": "pci_stage",
      "ask_when": "The assessment type is absent.",
      "header": "Assess Type",
      "question": "What kind of PCI assessment is this?",
      "options": [
        {
          "label": "Readiness review (Recommended)",
          "description": "Identify gaps before formal assessment."
        },
        {
          "label": "ROC support",
          "description": "Organize QSA evidence."
        },
        {
          "label": "SAQ support",
          "description": "Tailor evidence to self-assessment."
        }
      ]
    },
    {
      "id": "pci_scope",
      "ask_when": "The CDE boundary is unclear.",
      "header": "CDE Scope",
      "question": "How should an uncertain CDE boundary be handled?",
      "options": [
        {
          "label": "Map CDE scope (Recommended)",
          "description": "Identify account-data systems, connected systems, and flows before assessing."
        },
        {
          "label": "Assess supplied boundary",
          "description": "Use a supplied final boundary and disclose unverified assumptions."
        },
        {
          "label": "Validate supplied draft",
          "description": "Test a supplied preliminary boundary and mark unresolved scope."
        }
      ]
    },
    {
      "id": "pci_segment",
      "ask_when": "Segmentation reliance is unclear.",
      "header": "Segmentation",
      "question": "How should uncertain segmentation reliance be handled?",
      "options": [
        {
          "label": "Verify segmentation (Recommended)",
          "description": "Test segmentation design and evidence before reducing scope."
        },
        {
          "label": "No scope reduction",
          "description": "Treat connected networks as in scope without relying on segmentation."
        },
        {
          "label": "Use verified segmentation",
          "description": "Apply a supplied validated segmentation boundary."
        }
      ]
    },
    {
      "id": "pci_evidence",
      "ask_when": "Evidence completeness is unclear.",
      "header": "Evidence",
      "question": "How should uncertain evidence completeness be handled?",
      "options": [
        {
          "label": "Inventory evidence (Recommended)",
          "description": "Identify configuration, reviews, logs, scans, and records before grading."
        },
        {
          "label": "Assess supplied artifacts",
          "description": "Assess only supplied evidence and disclose procedural gaps."
        },
        {
          "label": "Build evidence request",
          "description": "List required artifacts and samples without grading implementation."
        }
      ]
    },
    {
      "id": "pci_output",
      "ask_when": "The deliverable is absent.",
      "header": "Output",
      "question": "What deliverable is needed?",
      "options": [
        {
          "label": "Requirement matrix (Recommended)",
          "description": "Map evidence, gaps, and remediation."
        },
        {
          "label": "Segmentation report",
          "description": "Emphasize CDE isolation."
        },
        {
          "label": "Executive brief",
          "description": "Emphasize scope risk and top actions."
        }
      ]
    },
    {
      "id": "hipaa_role",
      "ask_when": "HIPAA organizational role is absent.",
      "header": "Org Role",
      "question": "How should an unspecified HIPAA responsibility be handled?",
      "options": [
        {
          "label": "Confirm responsibility (Recommended)",
          "description": "Establish the organization's HIPAA responsibility before assigning safeguards."
        },
        {
          "label": "Use supplied single-role scope",
          "description": "Use one exact supplied covered-entity or business-associate role from Other."
        },
        {
          "label": "Use supplied combined scope",
          "description": "Assess the supplied combined covered-entity and business-associate scope."
        }
      ]
    },
    {
      "id": "hipaa_goal",
      "ask_when": "Review purpose is absent.",
      "header": "Goal",
      "question": "What is the purpose of this HIPAA review?",
      "options": [
        {
          "label": "Risk assessment (Recommended)",
          "description": "Identify ePHI risks and remediation."
        },
        {
          "label": "Audit evidence",
          "description": "Organize audit artifacts."
        },
        {
          "label": "Design review",
          "description": "Review architecture without operational claims."
        }
      ]
    },
    {
      "id": "hipaa_scope",
      "ask_when": "The ePHI boundary is unclear.",
      "header": "ePHI Scope",
      "question": "How should an uncertain ePHI boundary be handled?",
      "options": [
        {
          "label": "Map ePHI scope (Recommended)",
          "description": "Identify systems, flows, users, and parties before assessing."
        },
        {
          "label": "Assess supplied boundary",
          "description": "Use a supplied final boundary and disclose unverified assumptions."
        },
        {
          "label": "Validate supplied draft",
          "description": "Test a supplied preliminary boundary and mark unresolved scope."
        }
      ]
    },
    {
      "id": "hipaa_vendor",
      "ask_when": "Third-party ePHI path scope is unclear.",
      "header": "Vendors",
      "question": "How should unresolved third-party ePHI path scope be handled?",
      "options": [
        {
          "label": "Inventory paths first (Recommended)",
          "description": "Identify vendor, remote-access, cloud, and transmission paths before selecting scope."
        },
        {
          "label": "Use supplied all paths",
          "description": "Assess the supplied complete set of third-party ePHI paths."
        },
        {
          "label": "Use supplied named paths",
          "description": "Limit assessment to the supplied named third-party paths."
        }
      ]
    },
    {
      "id": "hipaa_evidence",
      "ask_when": "Evidence period is unclear.",
      "header": "Evidence",
      "question": "How should an uncertain evidence period be handled?",
      "options": [
        {
          "label": "Inventory evidence (Recommended)",
          "description": "Identify dated records and current configuration before making period claims."
        },
        {
          "label": "Assess current state",
          "description": "Limit conclusions to present technical state."
        },
        {
          "label": "Build evidence request",
          "description": "List required dated evidence without grading effectiveness."
        }
      ]
    },
    {
      "id": "hipaa_output",
      "ask_when": "Report emphasis is absent.",
      "header": "Output",
      "question": "What should the report emphasize?",
      "options": [
        {
          "label": "Safeguard matrix (Recommended)",
          "description": "Map evidence, gaps, risk, and remediation."
        },
        {
          "label": "Risk register",
          "description": "Emphasize likelihood, impact, owners, and treatment."
        },
        {
          "label": "Executive brief",
          "description": "Summarize exposure and top actions."
        }
      ]
    },
    {
      "id": "cmmc_basis",
      "ask_when": "The governing framework or revision is absent.",
      "header": "Basis",
      "question": "How should an unspecified assessment framework be resolved?",
      "options": [
        {
          "label": "Confirm framework first (Recommended)",
          "description": "Confirm the governing framework and revision before mapping controls."
        },
        {
          "label": "Use supplied CMMC Level 2",
          "description": "Assess against the supplied CMMC Level 2 requirements."
        },
        {
          "label": "Use supplied NIST revision",
          "description": "Assess against the supplied NIST SP 800-171 revision."
        }
      ]
    },
    {
      "id": "cmmc_overlay",
      "ask_when": "Applicable DFARS or customer overlays are unclear.",
      "header": "Overlay",
      "question": "How should an unspecified contractual overlay be handled?",
      "options": [
        {
          "label": "Inventory overlays first (Recommended)",
          "description": "Confirm applicable DFARS and customer requirements before adding controls."
        },
        {
          "label": "Use supplied overlay",
          "description": "Apply the complete supplied DFARS or customer overlay."
        },
        {
          "label": "Standard only",
          "description": "Use the selected standard without an additive contractual overlay."
        }
      ]
    },
    {
      "id": "cmmc_stage",
      "ask_when": "Assessment stage is absent.",
      "header": "Stage",
      "question": "How should an unspecified assessment stage be resolved?",
      "options": [
        {
          "label": "Confirm stage first (Recommended)",
          "description": "Confirm the lifecycle stage before selecting an assessment workflow."
        },
        {
          "label": "Use supplied pre-assessment",
          "description": "Treat the supplied stage as readiness work before formal assessment."
        },
        {
          "label": "Use supplied formal assessment",
          "description": "Treat the supplied stage as formal-assessment preparation."
        }
      ]
    },
    {
      "id": "cmmc_boundary",
      "ask_when": "The CUI boundary maturity is unknown.",
      "header": "CUI Scope",
      "question": "How should an uncertain CUI boundary be handled?",
      "options": [
        {
          "label": "Map boundary first (Recommended)",
          "description": "Identify CUI assets, flows, and protection dependencies before assessing."
        },
        {
          "label": "Assess supplied boundary",
          "description": "Use a supplied final boundary and disclose unverified assumptions."
        },
        {
          "label": "Validate supplied draft",
          "description": "Test a supplied draft and mark unresolved scope."
        }
      ]
    },
    {
      "id": "cmmc_assets",
      "ask_when": "Asset classes in scope are unclear.",
      "header": "Assets",
      "question": "How should an unspecified CUI asset scope be resolved?",
      "options": [
        {
          "label": "Inventory assets first (Recommended)",
          "description": "Identify CUI assets, security protection assets, and adjacent dependencies before selecting scope."
        },
        {
          "label": "Use supplied CUI boundary",
          "description": "Assess the supplied complete set of CUI and security protection assets."
        },
        {
          "label": "Use supplied enterprise scope",
          "description": "Assess the supplied complete environment including systems that affect CUI protection."
        }
      ]
    },
    {
      "id": "cmmc_evidence",
      "ask_when": "Evidence completeness is unclear.",
      "header": "Evidence",
      "question": "How should uncertain evidence completeness be handled?",
      "options": [
        {
          "label": "Inventory evidence (Recommended)",
          "description": "Identify configurations, logs, approvals, reviews, and procedures before grading."
        },
        {
          "label": "Assess supplied artifacts",
          "description": "Assess only supplied evidence and disclose practice gaps."
        },
        {
          "label": "Build evidence request",
          "description": "List required evidence without grading implementation."
        }
      ]
    },
    {
      "id": "cmmc_output",
      "ask_when": "The deliverable is absent.",
      "header": "Output",
      "question": "Which deliverable is most useful?",
      "options": [
        {
          "label": "Assessment matrix (Recommended)",
          "description": "Provide mappings, evidence, gaps, and remediation."
        },
        {
          "label": "SSP narrative",
          "description": "Emphasize implementer-ready SSP language."
        },
        {
          "label": "POAM actions",
          "description": "Emphasize owners, milestones, and residual risk."
        }
      ]
    },
    {
      "id": "cis_goal",
      "ask_when": "The requested assessment outcome is absent.",
      "header": "Goal",
      "question": "What outcome should this CIS assessment produce?",
      "options": [
        {
          "label": "Gap assessment (Recommended)",
          "description": "Identify safeguards, evidence gaps, and remediation priorities."
        },
        {
          "label": "Evidence package",
          "description": "Organize evidence for an existing assessment."
        },
        {
          "label": "Control mapping",
          "description": "Map controls without grading implementation."
        }
      ]
    },
    {
      "id": "cis_version",
      "ask_when": "The governing CIS Controls version is absent.",
      "header": "CIS Version",
      "question": "How should an unspecified governing CIS Controls version be resolved?",
      "options": [
        {
          "label": "Confirm version first (Recommended)",
          "description": "Confirm the governing version and any organizational crosswalk before grading."
        },
        {
          "label": "Use supplied CIS v8.1",
          "description": "Apply CIS Controls v8.1 as explicitly supplied."
        },
        {
          "label": "Use supplied CIS v8",
          "description": "Apply CIS Controls v8 as explicitly supplied."
        }
      ]
    },
    {
      "id": "cis_ig",
      "ask_when": "The Implementation Group is absent and affects safeguard scope.",
      "header": "CIS Group",
      "question": "Which Implementation Group should be assessed?",
      "options": [
        {
          "label": "IG2 (Recommended)",
          "description": "Assess IG1 and IG2 for a typical enterprise."
        },
        {
          "label": "IG1",
          "description": "Limit scope to essential cyber hygiene."
        },
        {
          "label": "IG3",
          "description": "Include all three groups."
        }
      ]
    },
    {
      "id": "cis_scope",
      "ask_when": "Firewall estate scope is absent.",
      "header": "Scope",
      "question": "How should an unspecified firewall estate scope be resolved?",
      "options": [
        {
          "label": "Inventory estate first (Recommended)",
          "description": "Inventory relevant devices and boundaries before selecting assessment scope."
        },
        {
          "label": "Use supplied full estate",
          "description": "Assess the supplied complete firewall estate and all its boundaries."
        },
        {
          "label": "Use supplied named boundary",
          "description": "Limit assessment to the supplied named system or segment."
        }
      ]
    },
    {
      "id": "cis_evidence",
      "ask_when": "Evidence completeness is unclear.",
      "header": "Evidence",
      "question": "How should uncertain evidence completeness be handled?",
      "options": [
        {
          "label": "Inventory evidence (Recommended)",
          "description": "Identify configurations, logs, reviews, tickets, and operating records before grading."
        },
        {
          "label": "Assess supplied artifacts",
          "description": "Assess only supplied evidence and disclose coverage gaps."
        },
        {
          "label": "Build evidence request",
          "description": "List required evidence without grading implementation."
        }
      ]
    },
    {
      "id": "cis_output",
      "ask_when": "Deliverable emphasis is absent.",
      "header": "Output",
      "question": "What deliverable should be emphasized?",
      "options": [
        {
          "label": "Matrix and plan (Recommended)",
          "description": "Produce the safeguard matrix, gaps, and remediation plan."
        },
        {
          "label": "Evidence request",
          "description": "Emphasize missing assessment artifacts."
        },
        {
          "label": "Executive summary",
          "description": "Emphasize risk, coverage, and top actions."
        }
      ]
    },
    {
      "id": "iso_goal",
      "ask_when": "Engagement type is absent.",
      "header": "Audit Goal",
      "question": "What kind of ISO 27001 activity is this?",
      "options": [
        {
          "label": "Internal readiness (Recommended)",
          "description": "Identify evidence and operation gaps."
        },
        {
          "label": "Certification audit",
          "description": "Prepare certification or surveillance evidence."
        },
        {
          "label": "Corrective action",
          "description": "Focus on known findings."
        }
      ]
    },
    {
      "id": "iso_scope",
      "ask_when": "The ISMS boundary is unclear.",
      "header": "ISMS Scope",
      "question": "How should an uncertain ISMS boundary be handled?",
      "options": [
        {
          "label": "Map ISMS scope (Recommended)",
          "description": "Identify organizational and system boundaries before assessing."
        },
        {
          "label": "Assess supplied boundary",
          "description": "Use a supplied final boundary and disclose unverified assumptions."
        },
        {
          "label": "Validate supplied draft",
          "description": "Test a supplied draft and mark unresolved scope."
        }
      ]
    },
    {
      "id": "iso_soa",
      "ask_when": "Statement of Applicability evidence is absent.",
      "header": "SoA",
      "question": "How should absent Statement of Applicability evidence be handled?",
      "options": [
        {
          "label": "Inventory SoA first (Recommended)",
          "description": "Determine whether current, draft, or supporting applicability records exist."
        },
        {
          "label": "Use supplied SoA",
          "description": "Apply the supplied organizational decisions and disclose evidence gaps."
        },
        {
          "label": "Use generic mapping",
          "description": "Map Annex A without organizational applicability claims."
        }
      ]
    },
    {
      "id": "iso_basis",
      "ask_when": "Control applicability basis is unclear.",
      "header": "Basis",
      "question": "How should an uncertain control-applicability basis be handled?",
      "options": [
        {
          "label": "Confirm basis first (Recommended)",
          "description": "Establish the governing SoA, risk treatment plan, or overlay before conclusions."
        },
        {
          "label": "Use supplied SoA basis",
          "description": "Follow the supplied organizational applicability decisions."
        },
        {
          "label": "Use Annex A baseline",
          "description": "Map Annex A without organizational applicability claims."
        }
      ]
    },
    {
      "id": "iso_period",
      "ask_when": "Operating evidence period is unclear.",
      "header": "Evidence",
      "question": "How should an uncertain operating-evidence period be handled?",
      "options": [
        {
          "label": "Confirm period first (Recommended)",
          "description": "Establish the assessment period and available dated samples before effectiveness claims."
        },
        {
          "label": "Assess current state",
          "description": "Limit conclusions to present technical state."
        },
        {
          "label": "Assess control design",
          "description": "Evaluate intended design without operating effectiveness claims."
        }
      ]
    },
    {
      "id": "iso_output",
      "ask_when": "Deliverable is absent.",
      "header": "Output",
      "question": "What deliverable is needed?",
      "options": [
        {
          "label": "Control matrix (Recommended)",
          "description": "Provide mapping, evidence, gaps, and actions."
        },
        {
          "label": "Audit evidence",
          "description": "Emphasize traceable artifacts."
        },
        {
          "label": "Risk treatment",
          "description": "Emphasize treatment and residual risk."
        }
      ]
    },
    {
      "id": "soc2_type",
      "ask_when": "Engagement type is absent.",
      "header": "Report Type",
      "question": "What SOC 2 engagement is being supported?",
      "options": [
        {
          "label": "Readiness review (Recommended)",
          "description": "Identify gaps before examination."
        },
        {
          "label": "Type I",
          "description": "Assess a point in time."
        },
        {
          "label": "Type II",
          "description": "Assess operation over a period."
        }
      ]
    },
    {
      "id": "soc2_tsc",
      "ask_when": "Trust Services categories are absent.",
      "header": "TSC Scope",
      "question": "How should unspecified Trust Services categories be resolved?",
      "options": [
        {
          "label": "Confirm categories first (Recommended)",
          "description": "Confirm every applicable Trust Services category before mapping criteria."
        },
        {
          "label": "Use supplied security-only scope",
          "description": "Assess only the supplied Security category scope."
        },
        {
          "label": "Use supplied expanded scope",
          "description": "Assess Security plus the exact supplied additional categories specified through Other."
        }
      ]
    },
    {
      "id": "soc2_period",
      "ask_when": "Evidence period is absent.",
      "header": "Period",
      "question": "How should an unspecified SOC 2 evidence period be handled?",
      "options": [
        {
          "label": "Confirm period first (Recommended)",
          "description": "Establish dates and available samples before operating-period conclusions."
        },
        {
          "label": "Assess point in time",
          "description": "Limit conclusions to current control design and state."
        },
        {
          "label": "Build evidence plan",
          "description": "Identify retention and sampling needs without grading operation."
        }
      ]
    },
    {
      "id": "soc2_system",
      "ask_when": "System description or control matrix availability is unclear.",
      "header": "System Docs",
      "question": "How should incomplete system-boundary evidence be handled?",
      "options": [
        {
          "label": "Map system first (Recommended)",
          "description": "Identify services, infrastructure, people, data, and control ownership before grading."
        },
        {
          "label": "Use supplied documents",
          "description": "Assess the supplied system description and control matrix while disclosing gaps."
        },
        {
          "label": "Build discovery request",
          "description": "List missing boundary and ownership evidence without grading."
        }
      ]
    },
    {
      "id": "soc2_vendor",
      "ask_when": "Subservice organization treatment is unclear.",
      "header": "Providers",
      "question": "How should uncertain subservice-organization treatment be handled?",
      "options": [
        {
          "label": "Inventory vendors first (Recommended)",
          "description": "Identify subservice organizations and per-vendor governance decisions before assessment."
        },
        {
          "label": "Use supplied uniform treatment",
          "description": "Apply one supplied carve-out or inclusive method consistently across all vendors."
        },
        {
          "label": "Use supplied mixed treatment",
          "description": "Apply supplied per-vendor carve-out and inclusive treatments and document each boundary."
        }
      ]
    },
    {
      "id": "soc2_output",
      "ask_when": "Deliverable is absent.",
      "header": "Output",
      "question": "What deliverable should be emphasized?",
      "options": [
        {
          "label": "Control matrix (Recommended)",
          "description": "Provide criteria mapping, evidence, gaps, and remediation."
        },
        {
          "label": "Evidence request",
          "description": "Emphasize period artifacts and samples."
        },
        {
          "label": "Management brief",
          "description": "Summarize exceptions and top actions."
        }
      ]
    }
  ]
}
```
