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
      "id": "opnsense_completeness",
      "ask_when": "The input is API or tool output, a fragment, or a redacted backup.",
      "header": "Completeness",
      "question": "How should a partial or redacted input be handled?",
      "options": [
        {
          "label": "Confirm coverage first (Recommended)",
          "description": "Confirm which sections and pages exist and whether a full backup is available."
        },
        {
          "label": "Parse as partial",
          "description": "Parse what is present and mark absent or redacted values as unknown."
        }
      ]
    },
    {
      "id": "opnsense_release",
      "ask_when": "The release is unknown and the input mixes legacy and MVC rules or has manual NAT rules.",
      "header": "Release",
      "question": "Which OPNsense release produced this input?",
      "options": [
        {
          "label": "Confirm release first (Recommended)",
          "description": "Check the firmware status page before relying on ordering or NAT mode behaviour."
        },
        {
          "label": "Assume 26.7",
          "description": "Apply the verified 26.7 behaviour and record the assumption."
        }
      ]
    },
    {
      "id": "opnsense_output",
      "ask_when": "The required parsing depth is absent.",
      "header": "Parse Depth",
      "question": "How should unspecified parsing depth be resolved?",
      "options": [
        {
          "label": "Confirm depth first (Recommended)",
          "description": "Confirm whether full normalization or focused extraction is required."
        },
        {
          "label": "Use full normalization",
          "description": "Populate the complete shared schema and run all quality gates."
        },
        {
          "label": "Use focused extraction",
          "description": "Extract only the sections required for the supplied investigation."
        }
      ]
    }
  ]
}
```
