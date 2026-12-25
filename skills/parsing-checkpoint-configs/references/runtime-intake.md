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
      "id": "checkpoint_completeness",
      "ask_when": "Pages, inline layers, ordered layers or the NAT rulebase are missing or cannot be verified.",
      "header": "Completeness",
      "question": "How should a possibly incomplete export be handled?",
      "options": [
        {
          "label": "Collect missing parts (Recommended)",
          "description": "Give the read-only commands and wait for the full export."
        },
        {
          "label": "Parse as partial",
          "description": "Parse what is present, mark it INCOMPLETE and draw no whole-policy conclusions."
        }
      ]
    },
    {
      "id": "checkpoint_gateway",
      "ask_when": "Rules name specific Install On gateways, or more than one gateway or package is present, and the target is unknown.",
      "header": "Gateway",
      "question": "Which gateway should the parsed policy describe?",
      "options": [
        {
          "label": "Name the gateway (Recommended)",
          "description": "Filter Install On and take zones and interfaces from that gateway."
        },
        {
          "label": "No single gateway",
          "description": "Disable gateway-specific rules as unexpressible and take no zones or interfaces."
        }
      ]
    },
    {
      "id": "checkpoint_layers",
      "ask_when": "The package has several ordered layers and composing them would be very large or largely impossible.",
      "header": "Layers",
      "question": "How should several ordered layers be represented?",
      "options": [
        {
          "label": "Compose into one list (Recommended)",
          "description": "One first-match list; pairs that cannot be intersected are disabled."
        },
        {
          "label": "One document per layer",
          "description": "Each marked necessary-but-not-sufficient and not for conversion."
        }
      ]
    },
    {
      "id": "checkpoint_output",
      "ask_when": "The required parsing depth is absent.",
      "header": "Parse Depth",
      "question": "How should unspecified parsing depth be resolved?",
      "options": [
        {
          "label": "Use full normalization (Recommended)",
          "description": "Populate the complete shared schema and run all quality gates."
        },
        {
          "label": "Use focused extraction",
          "description": "Extract only what the question needs."
        }
      ]
    }
  ]
}
```
