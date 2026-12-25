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
      "id": "sonicwall_completeness",
      "ask_when": "Zones, interfaces, objects, access rules or NAT policies are missing from the input.",
      "header": "Completeness",
      "question": "How should a partial export be handled?",
      "options": [
        {
          "label": "Collect the rest first (Recommended)",
          "description": "Supply the missing sections before drawing conclusions."
        },
        {
          "label": "Parse as partial",
          "description": "Parse what is present and mark absent sections unknown rather than empty."
        },
        {
          "label": "Parse as complete",
          "description": "Treat absent sections as not configured, and record that assumption."
        }
      ]
    },
    {
      "id": "sonicwall_exp",
      "ask_when": "The only input is an .exp, .epf or decoded settings file.",
      "header": "Export Type",
      "question": "How should an unsupported settings file be handled?",
      "options": [
        {
          "label": "Send CLI or API export (Recommended)",
          "description": "Supply show current-config output or SonicOS API responses."
        },
        {
          "label": "Describe the goal only",
          "description": "Explain what is needed so the smallest set of sections can be named."
        },
        {
          "label": "Stop here",
          "description": "Report that the file is not parsed and end the task."
        }
      ]
    },
    {
      "id": "sonicwall_mode",
      "ask_when": "Release or Classic versus Policy Mode cannot be determined from the input.",
      "header": "Rule Model",
      "question": "Which rule model does this firewall use?",
      "options": [
        {
          "label": "Confirm mode first (Recommended)",
          "description": "Check the release and mode before interpreting any rules."
        },
        {
          "label": "Classic Mode",
          "description": "Parse access rules per zone pair."
        },
        {
          "label": "Policy Mode",
          "description": "Preserve security policies as residual and normalize objects only."
        }
      ]
    },
    {
      "id": "sonicwall_output",
      "ask_when": "The required parsing depth is absent.",
      "header": "Parse Depth",
      "question": "How deep should the parse go?",
      "options": [
        {
          "label": "Confirm depth first (Recommended)",
          "description": "Confirm whether full normalization or focused extraction is required."
        },
        {
          "label": "Full normalization",
          "description": "Populate the whole shared schema and run all quality gates."
        },
        {
          "label": "Focused extraction",
          "description": "Extract only the sections the question needs."
        }
      ]
    }
  ]
}
```
