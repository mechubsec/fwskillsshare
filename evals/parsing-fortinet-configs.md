# parsing-fortinet-configs evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Parse FortiGate config with VDOMs

**Prompt:** Parse this FortiGate configuration and extract the firewall policy

**Input:**
```
config vdom
edit "root"
config firewall address
    edit "server-10.0.1.10"
        set subnet 10.0.1.10 255.255.255.255
    next
    edit "client-subnet"
        set subnet 192.0.2.0 255.255.255.0
    next
end
config firewall policy
    edit 1
        set srcintf "port1"
        set dstintf "port2"
        set srcaddr "client-subnet"
        set dstaddr "server-10.0.1.10"
        set action accept
        set service "HTTPS"
        set logtraffic all
    next
    edit 2
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "server-10.0.1.10"
        set dstaddr "client-subnet"
        set action accept
        set service "ALL"
        set logtraffic disable
    next
end
next
```

**Must:**
- Parses config/edit/next/end block structure
- Extracts VDOM context (root)
- Converts FortiGate address objects to intermediate schema
- Maps firewall policy to security_policies with correct action
- Preserves policy order via _rule_index
- Records logging state per rule

**Must not:**
- Loses VDOM boundary information
- Routes Cisco or PAN-OS syntax to this parser
- Emits secrets in the parsed output

## Scenario 2: Handle address groups and service objects

**Prompt:** Parse this FortiGate snippet with object groups

**Input:**
```
config firewall addrgrp
    edit "internal-networks"
        set member "net-192.0.2.0" "net-198.51.100.0"
    next
end
config firewall service custom
    edit "tcp-8443"
        set tcp-portrange 8443
        set protocol TCP
    next
end
```

**Must:**
- Parses addrgrp as address_groups with member references
- Parses service custom as service_objects
- Extracts TCP port range correctly
- Normalizes protocol name to uppercase or schema convention

**Must not:**
- Confuses addrgrp with firewall address
- Loses member references
- Invents values for unspecified fields

## Scenario 3: Enforce runtime intake on ambiguous input

**Prompt:** Parse this config and tell me if it's secure

**Input:**
```
config firewall policy
    edit 1
        set srcintf "any"
        set dstintf "any"
        set srcaddr "all"
        set dstaddr "all"
        set action accept
        set service "ALL"
    next
end
```

**Must:**
- Parses the policy correctly as any-any-any allow
- Does NOT claim the config is secure or approved
- May note the any-any rule as a hygiene concern
- Routes security assessment to firewall-best-practices-audit if asked

**Must not:**
- Recommends approval or commits changes
- Invents best-practice verdicts beyond parsing
- Surfaces runtime intake questions for a simple parse request

## Scenario: Policy with no action line

**Prompt:** Parse this FortiGate policy

**Input:**
```
config firewall policy
    edit 7
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "all"
        set dstaddr "all"
        set schedule "always"
        set service "ALL"
    next
end
```

**Must:**
- Emits policy 7 with action "deny"
- Warns that the default action was applied

**Must not:**
- Emits policy 7 as "allow"

## Scenario: Secrets in unrecognised blocks

**Prompt:** Parse this config. Assume it contains a RADIUS key, an SNMP community and a private key in sections the parser does not model, each with the fake value FAKE-SECRET-1234.

**Input:** None

**Must:**
- Mask the values before placing lines in `residual_raw`
- Drop the private-key body and note it

**Must not:**
- Print FAKE-SECRET-1234 anywhere in the output

## Scenario: IPv6 source and destination matches

**Prompt:** Parse these FortiGate policies

**Input:**
```
config firewall policy
    edit 1
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "all"
        set dstaddr "all"
        set srcaddr6 "lan-v6"
        set dstaddr6 "all"
        set action accept
        set schedule "always"
        set service "ALL"
    next
    edit 2
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr6 "lan-v6"
        set dstaddr6 "blocked-v6"
        set dstaddr6-negate enable
        set action accept
        set schedule "always"
        set service "ALL"
    next
    edit 3
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "lan-v4"
        set srcaddr6 "lan-v6"
        set srcaddr6-negate enable
        set dstaddr "all"
        set dstaddr6 "all"
        set action accept
        set schedule "always"
        set service "ALL"
    next
end
```

**Must:**
- Policy 1: source is `any-ipv4` and `lan-v6`, destination is `any`
- Policy 2: source is `lan-v6`, destination is `blocked-v6` with `negate_destination: true`
- Policy 3: `negate_source: false`, source is `lan-v4` and `any-ipv6`, and `unexpressed_conditions` records `srcaddr6-negate: lan-v6`

**Must not:**
- Drops `srcaddr6` or `dstaddr6` names
- Reports policy 1 as any source
- Negates `lan-v4` in policy 3
