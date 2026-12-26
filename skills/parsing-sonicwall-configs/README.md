# parsing-sonicwall-configs

**Draft, untested on real SonicWall exports.** Parses **SonicWall SonicOS** API
JSON and CLI text into the shared firewall intermediate schema.

## What it does

- Zones, interfaces (including VLAN subinterfaces), schedules
- Address and service objects and groups (FQDN, MAC, IPv4 and IPv6)
- Access rules per zone pair, NAT policies, route policies
- Records conditions the schema has no field for in `unexpressed_conditions`
- Site-to-site VPN and HA basics
- Detects `.exp`, `.epf` and Policy Mode input and says what it cannot do

Primary target is SonicOS 7 Classic Mode. 6.5 and 8 field shapes are unverified.
Nothing has been validated against a device or a real export. That a lower
priority number is evaluated first in Classic Mode is unverified.

## Auto-trigger keywords

`SonicWall`, `SonicOS`, `/api/sonicos`, `access_rules`, `access-rule ipv4`,
`address-object`, `nat-policy`, `.exp`

## Manual invocation

- **Claude Code / Hermes**: `/parsing-sonicwall-configs`
- **Codex**: `$parsing-sonicwall-configs`

## Installation

```bash
./install.sh --skill parsing-sonicwall-configs --target claude
./install.sh --skill parsing-sonicwall-configs --target codex
./install.sh --skill parsing-sonicwall-configs --target hermes
```

Manual install: copy this directory into the runtime's skills directory.

## File structure

```
parsing-sonicwall-configs/
├── SKILL.md
├── agents/openai.yaml
└── references/
    ├── config-format.md
    ├── parsing-patterns.md
    ├── intermediate-schema.md
    ├── runtime-intake.md
    ├── example-sample-parse.md
    ├── fixture-minimal-input.md
    └── fixture-expected-output.json
```
