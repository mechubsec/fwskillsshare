# parsing-checkpoint-configs

**Draft (0.1.0):** not yet validated against a real Check Point export.

Parses **Check Point R80+** management exports into the shared firewall schema.

## What it does

- Management API `show` JSON (access and NAT rulebases, objects, gateway,
  global properties), ShowPolicyPackage archives, Gaia clish interfaces/routes
- UID resolution, paging and completeness checks
- Inline layers flattened without widening; small ordered layers composed,
  large ones reported separately
- Conditions the schema cannot hold recorded in `unexpressed_conditions`
- Automatic and manual NAT (services, port forwards, disabled rows), secret
  redaction

Not covered: R77 and older, `.C` files; Threat Prevention, HTTPS Inspection and
VPN communities are recorded but not parsed.

## Manual invocation

- **Claude Code / Hermes**: `/parsing-checkpoint-configs`
- **Codex**: `$parsing-checkpoint-configs`

## Installation

```bash
./install.sh --skill parsing-checkpoint-configs --target claude   # or codex, hermes, all
```
