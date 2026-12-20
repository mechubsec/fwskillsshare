# Runtime Intake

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
      "id": "sse_design",
      "ask_when": "The resilience design (DPD only, dual tunnel, or combined) is absent.",
      "header": "Design",
      "question": "Which resilience design should this link use?",
      "options": [
        {
          "label": "DPD plus dual tunnels (Recommended)",
          "description": "DPD across peers inside each POP and route preference between POPs, with revert to the primary."
        },
        {
          "label": "Dual tunnels, route preference",
          "description": "One tunnel per POP with vpn-monitor or DPD; reverts to the primary but uses more of the tenant tunnel limit."
        },
        {
          "label": "DPD only, one gateway",
          "description": "One tunnel at a time; fewest tunnels but no revert to the primary POP."
        }
      ]
    },
    {
      "id": "sse_platform",
      "ask_when": "The SRX model, Junos release, or whether the junos-ike (IKED) package is installed is absent.",
      "header": "Platform",
      "question": "How should the SRX platform and IKED basis be resolved?",
      "options": [
        {
          "label": "Inspect device first (Recommended)",
          "description": "Read the model, Junos release and show version | match ike read-only before choosing a design."
        },
        {
          "label": "IKED present, 23.4R1 or later",
          "description": "Plan multi-peer gateways and note that only 23.4R1 is a source claim."
        },
        {
          "label": "No IKED or older release",
          "description": "Multi-peer DPD failover does not apply; fall back to route-preference dual tunnels."
        }
      ]
    },
    {
      "id": "sse_failopen",
      "ask_when": "Whether traffic may break out locally when both POPs are down is absent.",
      "header": "Fail-open",
      "question": "What should happen when both SSE POPs are unreachable?",
      "options": [
        {
          "label": "Fail closed (Recommended)",
          "description": "Do not import the default route; clients lose internet access rather than bypass SSE inspection."
        },
        {
          "label": "Fail open to local breakout",
          "description": "Import a least-preferred default from the internet instance, with local policy and NAT, accepting reduced inspection."
        },
        {
          "label": "Unsure",
          "description": "Describe the data sensitivity and compliance needs first, then decide."
        }
      ]
    },
    {
      "id": "sse_peers",
      "ask_when": "The POP peer addresses or whether DNS names will be used are absent.",
      "header": "Peers",
      "question": "How will the POP peers be specified?",
      "options": [
        {
          "label": "Explicit POP IPs (Recommended)",
          "description": "List each POP's termination addresses, up to five per gateway, and review them periodically."
        },
        {
          "label": "FQDN resolved at commit",
          "description": "The SRX resolves the name only at configuration time; plan a re-commit procedure."
        },
        {
          "label": "Unknown",
          "description": "Read the SSE tunnel documentation and portal first."
        }
      ]
    },
    {
      "id": "sse_mgmt",
      "ask_when": "Whether Security Director Cloud or CLI manages the SRX is absent.",
      "header": "Management",
      "question": "How is this SRX managed?",
      "options": [
        {
          "label": "CLI or Junos MCP (Recommended)",
          "description": "Plan set commands, optionally in Junos groups."
        },
        {
          "label": "Security Director Cloud",
          "description": "Plan a configuration template; policies stay in the policy editor because SD does not manage Junos groups."
        },
        {
          "label": "Both",
          "description": "Keep one owner per object to avoid drift."
        }
      ]
    },
    {
      "id": "sse_oob",
      "ask_when": "A live change or failover test is requested and out-of-band access to the SRX is not confirmed.",
      "header": "OOB access",
      "question": "Is console or out-of-band access available on the SRX being changed?",
      "options": [
        {
          "label": "Available (Recommended)",
          "description": "Proceed with a commit-confirmed plan; routing-instance and filter mistakes can cut management."
        },
        {
          "label": "Not available",
          "description": "Stop until out-of-band access exists."
        },
        {
          "label": "Unsure",
          "description": "Confirm access before any change."
        }
      ]
    },
    {
      "id": "sse_scope",
      "ask_when": "The deliverable scope is absent.",
      "header": "Scope",
      "question": "What should this run deliver?",
      "options": [
        {
          "label": "Plan and config draft (Recommended)",
          "description": "Produce a de-identified candidate configuration and verification plan without touching a device."
        },
        {
          "label": "Review supplied config",
          "description": "Review a supplied configuration against the article constraints and report gaps."
        },
        {
          "label": "Troubleshoot live",
          "description": "Run approved read-only checks on a live SRX to isolate where the link fails."
        }
      ]
    }
  ]
}
```
