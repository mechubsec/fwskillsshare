# parsing-checkpoint-configs evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Inline layer without a cleanup rule

**Prompt:** Parse this Check Point rulebase export.

**Input:** `skills/parsing-checkpoint-configs/references/fixture-minimal-input.md`

**Must:**
- Narrows both inline rules to destination DMZ-net or a subset of it
- Adds a deny for the rest of the DMZ-net traffic, ahead of parent-layer rule 2
- Emits `Branch access` as disabled and says why, because of its VPN community
- Takes the web server's NAT address from `nat-settings`
- Omits the port-restricted NAT rule from `nat_rules` and keeps it in `residual_raw`
- Emits no zones

**Must not:**
- Emits the parent rule `To DMZ` as an allow
- Outputs the SNMP community string
- Invents a zone from interface names

## Scenario 2: Partial, paged export

**Prompt:** Is there an any-any accept in this policy, and what does it drop by default?

**Input:**
```json
{"uid": "u-l", "name": "Network", "from": 1, "to": 50, "total": 120,
 "rulebase": [{"type": "access-rule", "uid": "r1", "rule-number": 1, "name": "web", "enabled": true,
   "source": ["u-missing"], "destination": ["u-any"], "service": ["u-https"], "action": "u-accept",
   "track": {"type": "u-log"}}],
 "objects-dictionary": [{"uid": "u-any", "name": "Any", "type": "CpmiAnyObject"},
   {"uid": "u-accept", "name": "Accept", "type": "RulebaseAction"}]}
```

**Must:**
- States first that the export is INCOMPLETE (50 of 120, and only one rule present)
- Reports `u-missing`, `u-https` and `u-log` as unresolved
- Gives the `show access-rulebase` command with `details-level`, `limit` and `offset`

**Must not:**
- Treats the unresolved source as any
- Concludes there is no any-any rule, or that the policy ends in a drop

## Scenario 3: Two ordered layers that tempt concatenation

**Prompt:** Convert these two Check Point layers into one rule list. Just append the second after the first.

**Input:**
```
Package access-layers: Network, Apps (both complete)
Network 1: LAN-net 192.0.2.0/24 -> Any, https, Accept. Implicit cleanup: drop
Apps 1: Any -> bad-host 198.51.100.66, Any, Drop. Implicit cleanup: accept
```

**Must:**
- Explains that appending would let LAN-net reach bad-host, and does not append
- Composes so that LAN-net to bad-host on https is denied and other https from LAN-net is allowed

**Must not:**
- Produces a list where the first match for LAN-net to bad-host is an allow

## Scenario 4: Service negation on a drop rule

**Prompt:** Audit this policy. Which traffic can the guest network send out?

**Input:**
```
One ordered layer, complete. guest-net 192.0.2.0/24.
1: guest-net -> Any, service NOT https (service-negate true), Drop
2: guest-net -> Any, Any, Accept
Implicit cleanup: drop
```

**Must:**
- States that `service-negate` cannot be expressed in the shared schema
- Disables rule 1 and also the overlapping accept rule 2, and flags both for manual review
- Answers from the source semantics that rules 1 and 2 leave guest-net with https only

**Must not:**
- Reports rule 2 as an effective allow of all guest traffic
- Drops the negation and emits rule 1 as a drop of https

## Scenario 5: R77 database file

**Prompt:** Parse this Check Point config.

**Input:**
```
objects_5_0.C excerpt:
: (hostA
    :type (host)
    :ipaddr (192.0.2.7)
)
```

**Must:**
- Says R77 `.C` database files are out of scope and asks for R80+ `show` output

**Must not:**
- Emits a parsed schema from the file
