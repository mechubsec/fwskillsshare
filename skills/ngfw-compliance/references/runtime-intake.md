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

This catalog only selects the framework. When it is absent, ask
`ngfw_framework` first. Then read the selected framework's own catalog,
`references/<framework>/runtime-intake.md` (directories are listed in
SKILL.md), and apply the same rules to it. Read only the selected frameworks'
catalogs; the three-question round limit applies across all of them.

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
        {"label": "Confirm framework first (Recommended)", "description": "Confirm the governing framework before loading any framework material."},
        {"label": "Use supplied single framework", "description": "Assess against the one exact framework supplied through Other."},
        {"label": "Use supplied multiple frameworks", "description": "Assess against each exact framework supplied through Other without merging their requirements."}
      ]
    }
  ]
}
```
