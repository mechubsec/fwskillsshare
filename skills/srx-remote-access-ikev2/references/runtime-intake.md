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
      "id": "ra_client",
      "ask_when": "The client type (native Android, iOS, Windows, or Juniper Secure Connect) is absent.",
      "header": "Client",
      "question": "Which remote-access client should this design target?",
      "options": [
        {"label": "Juniper Secure Connect (Recommended)", "description": "Plan a security remote-access profile with a supported client, optional JIMS identity and tenant VRF landing."},
        {"label": "Native Android IKEv2", "description": "Plan a dynamic IKEv2 gateway with RADIUS authorization and config-payload addressing for the built-in Android client."},
        {"label": "Native iOS or Windows", "description": "Treat as unevidenced: the source reports iOS dropping at the first rekey and does not cover Windows."}
      ]
    },
    {
      "id": "ra_platform",
      "ask_when": "The SRX model, Junos release, or whether the junos-ike (IKED) package is installed is absent.",
      "header": "Platform",
      "question": "How should the SRX platform and IKED basis be resolved?",
      "options": [
        {"label": "Inspect device first (Recommended)", "description": "Read the model, Junos release and show version | match ike read-only before choosing a design."},
        {"label": "IKED present, supported release", "description": "Plan on the supplied model and release and note which source release each claim came from."},
        {"label": "SRX300 series or no IKED", "description": "Stop a native-client design because the sources say it needs IKED, but confirm release support before ruling out Secure Connect."}
      ]
    },
    {
      "id": "ra_auth",
      "ask_when": "The authentication method (certificates, seeded PSK, EAP) is absent for a native-client design.",
      "header": "Auth method",
      "question": "Which authentication method should the native client use?",
      "options": [
        {"label": "RSA certificates (Recommended)", "description": "Mutual RSA certificates with RADIUS authorization from the IKE-ID; ECDSA and EAP-TLS are not in vanilla Android."},
        {"label": "Seeded PSK", "description": "Per-user PSK derived from a seed and the IKE-ID; weaker for leakage and manageability."},
        {"label": "EAP-MSCHAPv2 or EAP-TLS", "description": "Treat as client-specific: native Android MSCHAPv2 has a padding issue and EAP-TLS is vendor-specific."}
      ]
    },
    {
      "id": "ra_coexist",
      "ask_when": "Both PSK and certificate dial-up are requested and the available public addresses are unknown.",
      "header": "Addresses",
      "question": "How many public addresses are available for dial-up gateways?",
      "options": [
        {"label": "Address per scheme (Recommended)", "description": "Use one address per scheme and address family, because dynamic gateways with different IKE policies cannot share an address."},
        {"label": "One address only", "description": "Pick a single authentication scheme for that address."},
        {"label": "Unknown", "description": "Read interface and alias addresses first, then decide."}
      ]
    },
    {
      "id": "ra_tenancy",
      "ask_when": "Juniper Secure Connect is chosen and tenant separation or VRF landing is absent.",
      "header": "Tenancy",
      "question": "How should remote users be separated and landed?",
      "options": [
        {"label": "Tenant VRF per profile (Recommended)", "description": "One remote-access profile, st0 unit and VRF-bound zone per tenant, with unique client addresses."},
        {"label": "Single tenant, zone only", "description": "One profile and a normal security zone with no VRF landing."},
        {"label": "Existing EVPN/VXLAN fabric", "description": "Land users in a type-5 VRF; hand VRF-to-zone detail to the MPLS and MNHA skills."}
      ]
    },
    {
      "id": "ra_identity",
      "ask_when": "Juniper Secure Connect is chosen and user identity or group-based policy is not stated.",
      "header": "Identity",
      "question": "Does policy need user and group identity from JIMS?",
      "options": [
        {"label": "Yes, JIMS with AD (Recommended)", "description": "Plan the JIMS connection, domain option and source-identity policy match; the source ties this to Junos 24.4 and later."},
        {"label": "No, address-based policy", "description": "Skip JIMS and match on client address pools."},
        {"label": "Unsure", "description": "Describe the policy goal first, then decide."}
      ]
    },
    {
      "id": "ra_oob",
      "ask_when": "A live change is requested and out-of-band access to the SRX is not confirmed.",
      "header": "OOB access",
      "question": "Is console or out-of-band access available on the SRX being changed?",
      "options": [
        {"label": "Available (Recommended)", "description": "Proceed with a commit-confirmed plan, because host-inbound, web-management or tunnel mistakes can cut management."},
        {"label": "Not available", "description": "Stop until out-of-band access exists."},
        {"label": "Unsure", "description": "Confirm access before any change."}
      ]
    },
    {
      "id": "ra_scope",
      "ask_when": "The deliverable scope is absent.",
      "header": "Scope",
      "question": "What should this run deliver?",
      "options": [
        {"label": "Plan and config draft (Recommended)", "description": "Produce a de-identified candidate configuration and verification plan without touching a device."},
        {"label": "Review supplied config", "description": "Review a supplied configuration against the source constraints and report gaps."},
        {"label": "Troubleshoot live", "description": "Run approved read-only checks on a live SRX to isolate where a client fails."}
      ]
    }
  ]
}
```
