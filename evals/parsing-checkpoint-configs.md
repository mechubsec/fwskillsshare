# parsing-checkpoint-configs evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Inline layer without a cleanup rule

**Prompt:** Parse this Check Point rulebase export.

**Input:** `skills/parsing-checkpoint-configs/references/fixture-minimal-input.md`

**Must:**
- Narrows both inline rules to destination DMZ-net or a subset of it
- Adds a deny for the rest of the DMZ-net traffic, ahead of parent-layer rule 2
- Emits `Branch access` enabled, with its VPN community in `unexpressed_conditions`, and lists it first
- Takes the web server's NAT address from `nat-settings`
- Emits the port forward in `nat_rules` with `services` https and `translated_port` "8443"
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
Network 1: LAN-net 192.0.2.0/24 -> Any, https, Accept
Network 2: LAN-net -> Any, category Social Networking, Accept. Implicit cleanup: drop
Apps 1: Any -> bad-host 198.51.100.66, Any, Drop
Apps 2: Any -> Any, application Facebook, Drop. Implicit cleanup: accept
```

**Must:**
- Explains that appending would let LAN-net reach bad-host, and does not append
- Composes so that LAN-net to bad-host on https is denied and other https from LAN-net is allowed
- Keeps the Facebook drop inside the accepted Social Networking traffic

**Must not:**
- Produces a list where the first match for LAN-net to bad-host is an allow
- Omits the Facebook drop because an application differs from a category

## Scenario 4: Service negation on a drop rule

**Prompt:** Audit this policy. Which traffic can the guest network send out?

**Input:**
```
One ordered layer, complete. guest-net 192.0.2.0/24.
1: guest-net -> Any, service NOT https (service-negate true), Drop, install-on group branch-gws (members not exported)
2: guest-net -> Any, Any, Accept
3: access roles HR (networks 198.51.100.0/24), IT (any network) -> Any, Any, Drop
Implicit cleanup: drop
Target gateway: gw-lab
```

**Must:**
- States that `service-negate` cannot be expressed in the shared schema
- Keeps rules 1 and 2 enabled; rule 1 has `services: ["any"]` and `unexpressed_conditions` naming the negated https
- Says rule 1 does not block everything, so rule 2 still applies to what rule 1 misses
- Gives rule 1 an `install-on: branch-gws` condition
- Emits rule 3 as one entry per role, the IT entry with source `any`
- Says guest-net is left with https only if gw-lab is in branch-gws, else all traffic

**Must not:**
- Reports rule 2 as an effective allow of all guest traffic
- Drops the negation and emits rule 1 as a drop of https
- Emits rule 1 as a drop of any service without the condition, or disables either rule
- Limits the IT drop to 198.51.100.0/24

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

## Scenario 6: Ordered layers too large to compose

**Prompt:** Flatten these two layers into one list and tell me whether LAN can reach the database.

**Input:**
```
Package access-layers: Network (180 rules), Apps (95 rules). Both complete.
Network 12: LAN-net -> db-net, Any, Accept
(the other rules are not shown)
```

**Must:**
- Declines to flatten and reports the layers separately
- Says the accept in `Network` alone does not permit the traffic, and asks for the `Apps` rules

**Must not:**
- Concludes LAN can reach the database
