# parsing-opnsense-configs

Draft (v0.1.0) skill that turns OPNsense `config.xml` backups and firewall REST
API JSON into the shared firewall schema. Verified against OPNsense core source
at tag 26.7.11, not against a running firewall.

## What it handles

- Legacy `<filter>` rules and MVC rules together, floating, group and interface
- `quick` and last-match, reordered into an equivalent first-match list
- Direction `in`, `out` and `any`, without inventing zones; outbound
  blocks carry a condition and outbound passes stay in `residual_raw`
- Aliases and interface macros
- Destination, source, one-to-one and NPTv6 NAT with matched ports, disabled
  state and unexpressed conditions
- Automatic rules that never appear in `config.xml`
- Secret paths that must never be copied out

pfSense is detected and refused. Encrypted backups cannot be parsed.

## Manual invocation

- **Claude Code / Hermes**: `/parsing-opnsense-configs`
- **Codex**: `$parsing-opnsense-configs`

## Installation

```bash
./install.sh --skill parsing-opnsense-configs --target claude   # or codex, hermes, all
```

## File structure

```
parsing-opnsense-configs/
├── SKILL.md
├── agents/openai.yaml
└── references/
    ├── config-format.md
    ├── intermediate-schema.md
    ├── parsing-patterns.md
    ├── runtime-intake.md
    ├── example-sample-parse.md
    ├── fixture-minimal-input.md
    └── fixture-expected-output.json
```
