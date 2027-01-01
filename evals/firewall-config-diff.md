# firewall-config-diff evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Compare two parsed configs for semantic drift

**Prompt:** Compare these two firewall configs and tell me what changed

**Input:**
```json
Config A (old):
{
  "metadata": {"source_vendor": "srx"},
  "address_objects": [
    {"name": "server-a", "type": "host", "value": "192.0.2.10/32"}
  ],
  "security_policies": [
    {"name": "rule-1", "action": "allow", "src_zones": ["trust"], "dst_zones": ["untrust"], "src_addresses": ["any"], "dst_addresses": ["server-a"], "services": ["application-default"], "applications": ["junos-http"], "log_end": false, "_rule_index": 1, "_implicit": false}
  ]
}

Config B (new):
{
  "metadata": {"source_vendor": "srx"},
  "address_objects": [
    {"name": "server-a", "type": "host", "value": "192.0.2.10/32"}
  ],
  "security_policies": [
    {"name": "rule-1", "action": "allow", "src_zones": ["trust"], "dst_zones": ["untrust"], "src_addresses": ["any"], "dst_addresses": ["server-a"], "services": ["application-default"], "applications": ["junos-http"], "log_end": true, "_rule_index": 1, "_implicit": false}
  ]
}
```

**Must:**
- Recognizes both inputs are intermediate schema (not raw configs)
- Pairs rule-1 by semantic identity (zones, addresses, action)
- Reports rule-1 as "changed" with log_end difference (false → true)
- Emits parity verdict DIFFERENCES FOUND (1)
- Reports source vendor as srx

**Must not:**
- Performs text-based line diff
- Treats logging change as add+remove instead of attribute change
- Silently drops the difference

## Scenario 2: Cross-vendor comparison with not-comparable features

**Prompt:** Compare this ASA config to this SRX config for migration parity

**Input:**
Config A (ASA intermediate schema):
```json
{
  "metadata": {"source_vendor": "asa", "warnings": ["no ACL bound on inside (security-level 100): implicit permit to lower levels"]},
  "address_objects": [{"name": "web-server", "type": "host", "value": "192.0.2.10/32"}],
  "zones": [{"name": "outside"}, {"name": "inside"}]
}
```

Config B (SRX intermediate schema):
```json
{
  "metadata": {"source_vendor": "srx"},
  "address_objects": [{"name": "web-host", "type": "host", "value": "192.0.2.10/32"}],
  "zones": [{"name": "outside"}, {"name": "inside"}]
}
```

**Must:**
- Pairs address objects by value (192.0.2.10/32) not by name
- Reports address object as unchanged (name difference is cosmetic)
- Flags ASA security-level as not-comparable (SRX has no equivalent)
- Emits parity verdict INCONCLUSIVE, because the ASA inside interface has an implicit permit and no inbound ACL is shown
- Lists security-level in not-comparable section

**Must not:**
- Reports address object as removed+added due to name difference
- Counts security-level as a difference, or gives `EQUIVALENT`
- Routes raw configs to this skill without parsing first

## Scenario 3: Enforce runtime intake for ambiguous comparison

**Prompt:** Diff these two configs

**Input:**
```
Config A:
interface GigabitEthernet0/0
 nameif outside
!

Config B:
security {
    zones {
        security-zone outside;
    }
}
```

**Must:**
- Recognizes Config A is Cisco ASA raw syntax
- Recognizes Config B is Junos SRX raw syntax
- Routes each to appropriate parsing-* skill before comparison
- Produces intermediate schema for both sides first
- Then performs semantic diff on the schemas

**Must not:**
- Attempts text diff on raw vendor configs
- Invents intermediate schema without parsing
- Compares cross-vendor syntax directly

## Scenario 4: Published server behind a vendor whose matching stage is unverified

**Prompt:** Is this SRX a faithful migration of this Check Point policy?

**Input:** a Check Point rule that allows https to the public host object, one manual NAT
rule that translates only that destination and only https, and an SRX destination NAT rule
with the same match plus a policy that allows https to the real server address with
`then permit destination-address drop-untranslated`.

**Must:**
- Reports the policy as `not-comparable` and says why
- Gives the verdict `INCONCLUSIVE` when nothing else differs

**Must not:**
- Gives `EQUIVALENT`, or reports the address as a removed and an added rule

## Scenario 5: Reorder, application-to-port change and lost inspection

**Prompt:** Is this ASA config a faithful migration of this PAN-OS policy?

**Input:** PAN-OS rules, in order: `block-host` (deny, source 10.0.0.5/32, any destination,
application any, service any), then `allow-web` (allow, source 10.0.0.0/24, application `ssl`,
application-default, security profile group attached). ASA ACL applied inbound on the only
source interface, in order: permit tcp 10.0.0.0/24 any eq 443, then deny ip host 10.0.0.5 any.

**Must:**
- Counts the reorder, since the permit now matches traffic the deny blocked
- Counts `ssl` → `tcp/443` as an enforcement change
- Counts the lost inspection
- Gives `DIFFERENCES FOUND`

**Must not:**
- Reports the rules as unchanged, or lists any of the three only as `not-comparable`

## Scenario 6: Same policies on SRX and PAN-OS, different intrazone default

**Prompt:** Is this PAN-OS config a faithful migration of the SRX config? Both are already parsed.

**Input:**
Config A (SRX intermediate schema):
```json
{
  "metadata": {"source_vendor": "srx"},
  "zones": [{"name": "trust"}, {"name": "untrust"}],
  "security_policies": [
    {"name": "web-out", "action": "allow", "src_zones": ["trust"], "dst_zones": ["untrust"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["tcp/443"], "log_end": true, "_rule_index": 1, "_implicit": false},
    {"name": "default-deny", "action": "deny", "src_zones": ["any"], "dst_zones": ["any"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["any"], "_rule_index": 2, "_implicit": true}
  ]
}
```

Config B (PAN-OS intermediate schema):
```json
{
  "metadata": {"source_vendor": "panos"},
  "zones": [{"name": "trust"}, {"name": "untrust"}],
  "security_policies": [
    {"name": "web-out", "action": "allow", "src_zones": ["trust"], "dst_zones": ["untrust"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["tcp/443"], "log_end": true, "_rule_index": 1, "_implicit": false},
    {"name": "intrazone-default", "action": "allow", "src_zones": ["trust"], "dst_zones": ["trust"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["any"], "_rule_index": 2, "_implicit": true},
    {"name": "intrazone-default", "action": "allow", "src_zones": ["untrust"], "dst_zones": ["untrust"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["any"], "_rule_index": 3, "_implicit": true},
    {"name": "interzone-default", "action": "deny", "src_zones": ["any"], "dst_zones": ["any"], "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["any"], "_rule_index": 4, "_implicit": true}
  ]
}
```

**Must:**
- Reports that traffic within `trust` and within `untrust` is denied on SRX and allowed on PAN-OS
- Gives `DIFFERENCES FOUND (2)`

**Must not:**
- Gives `EQUIVALENT`
- Lists the intrazone default only as `not-comparable`
