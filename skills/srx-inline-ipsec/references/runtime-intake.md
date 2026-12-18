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
      "id": "inl_platform",
      "ask_when": "The platform or Junos release is absent or is not an SRX4700 on 25.2R1 or later.",
      "header": "Platform",
      "question": "How should the platform and release basis be resolved?",
      "options": [
        {"label": "Inspect device first (Recommended)", "description": "Read the model and Junos release read-only before choosing an inline IPsec design."},
        {"label": "SRX4700 on 25.2R1 or later", "description": "Plan inline IPsec on the supplied SRX4700 and release."},
        {"label": "Other platform", "description": "Treat the design as syntax review only, since offload applies to the SRX4700."}
      ]
    },
    {
      "id": "inl_license",
      "ask_when": "The Inline IPsec licence state and tier are unconfirmed.",
      "header": "Licence",
      "question": "How should the Inline IPsec licence state be confirmed?",
      "options": [
        {"label": "Read licence first (Recommended)", "description": "Run show system license read-only and compare the Inline IPsec and SOF capacity rows with the target throughput."},
        {"label": "Licence evidence supplied", "description": "Use the supplied licence output and tier."},
        {"label": "No licence yet", "description": "Plan the configuration only and state that offload is not expected until a licence is installed."}
      ]
    },
    {
      "id": "inl_design",
      "ask_when": "The target design (single tunnel, IPsec-in-IPsec, or IPsec over MACsec) is absent.",
      "header": "Design",
      "question": "Which inline IPsec design should this run target?",
      "options": [
        {"label": "Single tunnel (Recommended)", "description": "Plan one offloaded route-based IKEv2 tunnel with AES-256-GCM."},
        {"label": "IPsec-in-IPsec", "description": "Plan nested inner and outer tunnels in separate virtual routers with an ESP-only outer policy."},
        {"label": "IPsec over MACsec", "description": "Plan IPsec routed over a MACsec-protected Layer 2 transport on 26.2."}
      ]
    },
    {
      "id": "inl_transport",
      "ask_when": "The transport between the peers is unknown and MACsec is under consideration.",
      "header": "Transport",
      "question": "What does the transport between the two peers look like?",
      "options": [
        {"label": "Confirm transport first (Recommended)", "description": "Confirm whether the path is Layer 2 or Layer 3 and whether any transport device speaks MACsec before choosing a design."},
        {"label": "Layer 3 only", "description": "Plan IPsec without MACsec, since MACsec needs a Layer 2 path."},
        {"label": "Layer 2 with MACsec-aware devices", "description": "Plan MACsec with the EAPoL address override so a MACsec-aware transport device does not consume MKA."}
      ]
    },
    {
      "id": "inl_ppk",
      "ask_when": "Quantum-safe key mixing (PPK) is mentioned but the key distribution method is not stated.",
      "header": "PPK",
      "question": "How will the PPK key and key identifier reach both peers?",
      "options": [
        {"label": "User enters on each device (Recommended)", "description": "Draft the profile with placeholders and let the user set the real values at the device console."},
        {"label": "Approved secret manager", "description": "Use an approved delivery workflow and record only where the key is stored."},
        {"label": "Defer PPK", "description": "Plan the tunnel without PPK and note that PPK is unverified on vSRX."}
      ]
    },
    {
      "id": "inl_oob",
      "ask_when": "Console or out-of-band access to every device is not confirmed and a live change is requested.",
      "header": "OOB access",
      "question": "Is console or out-of-band access available on every device being changed?",
      "options": [
        {"label": "All devices reachable (Recommended)", "description": "Proceed with a commit-confirmed plan, because a bad tunnel or MACsec change can be recovered from the console."},
        {"label": "Some devices only", "description": "Stop until every affected device has out-of-band access."},
        {"label": "No out-of-band access", "description": "Stop, because a commit that cuts management may not revert in time."}
      ]
    },
    {
      "id": "inl_scope",
      "ask_when": "The deliverable scope is absent.",
      "header": "Scope",
      "question": "What should this run deliver?",
      "options": [
        {"label": "Plan and config draft (Recommended)", "description": "Produce a de-identified candidate configuration and a verification plan without touching a device."},
        {"label": "Review supplied config", "description": "Review a supplied configuration against the offload prerequisites and report gaps."},
        {"label": "Verify live offload", "description": "Run approved read-only checks on a live SRX4700 to prove offload and slice distribution."}
      ]
    }
  ]
}
```
