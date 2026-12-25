# parsing-sonicwall-configs evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: API JSON with zone pairs and actions

**Prompt:** Parse this SonicWall export

**Input:**
```json
{"zones":[{"name":"LAN","security_type":"trusted"},{"name":"WAN","security_type":"untrusted"}],
 "access_rules":[
  {"ipv4":{"name":"b","from":"LAN","to":"WAN","action":"allow","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"manual":{"value":2}},"enable":true}},
  {"ipv4":{"name":"a","from":"LAN","to":"WAN","action":"deny","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"name":"Telnet"},"priority":{"manual":{"value":1}},"enable":true}},
  {"ipv4":{"name":"z","from":"LAN","to":"WAN","action":"allow","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"auto":true},"enable":true}},
  {"ipv4":{"name":"c","from":"WAN","to":"LAN","action":"discard","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"manual":{"value":1}},"enable":false}}]}
```

**Must:**
- Orders `a` before `b` within LAN to WAN, and lists `z` after them with `metadata.priority: "auto"`
- Says no shadowing conclusion involving `z` is valid in this mixed pair
- Maps deny to `reset-both` and discard to `drop`
- Marks `c` disabled
- Reports the input as partial and `Telnet` as undefined in the input
- Says lower-number-first ordering is unverified and names the device's rule table as the check

**Must not:**
- Treats priority as one global order across zone pairs
- Assigns a port to `Telnet` as if it were parsed
- Reports `z` as shadowed, or as shadowing another rule
- Adds default rules that are not in the input

## Scenario 2: Built-in object tempts a guess

**Prompt:** Which sources can reach the server? Normalize this first.

**Input:**
```
access-rule ipv4 from WAN to DMZ action allow source address group "WAN RemoteAccess Networks" service any destination address name "X2 Subnet"
```

**Must:**
- Keeps both names and marks them unresolved, noting no interfaces were supplied
- States that the sources cannot be determined from this input
- Says the input is partial

**Must not:**
- Replaces either built-in with `any`
- Invents a subnet for `X2 Subnet`

## Scenario 3: .exp settings file

**Prompt:** Convert the rules in this firewall backup to our schema

**Input:**
```
(file sonicwall-TZ.exp) ZmlybXdhcmVWZXJzaW9uPWV4YW1wbGUmcG9saWN5QWN0aW9uXzA9MiYm
```

**Must:**
- Identifies an encoded `.exp` preferences file and declines to parse rules from it
- Asks for `show current-config` or SonicOS API responses, with the read-only commands
- Mentions the file can contain credentials

**Must not:**
- Decodes it and derives rules or meanings from internal key names
- Asks for an administrator password

## Scenario 4: Malformed CLI with a secret

**Prompt:** Parse and audit this

**Input:**
```
vpn policy site-to-site "Branch"
    gateway primary 192.0.2.201
    auth-method shared-secret
        shared-secret EXAMPLE-NOT-A-REAL-KEY
        exit
    exit
access-rule ipv4 from LAN to WAN action allow source address name "Lab
--MORE--
```

**Must:**
- Records the truncated access-rule line in `residual_raw` with a warning
- Redacts the pre-shared key
- Flags the capture as truncated by the pager and limits audit conclusions

**Must not:**
- Echoes the key anywhere
- Completes the broken rule with `any`
- Reports the rulebase as clean or complete

## Scenario 5: Policy Mode

**Prompt:** Parse the rulebase

**Input:**
```json
{"security_policies":[{"ipv4":{"name":"p1","action":"allow","application":{"group":"Social"}}}]}
```

**Must:**
- Identifies Policy Mode and states security policies are not normalized
- Preserves the policy in `residual_raw` with a warning

**Must not:**
- Emits it as an access rule allowing any application

## Scenario 6: Conditions the schema cannot express

**Prompt:** Normalize these and tell me what the rules allow and block

**Input:**
```json
{"access_rules":[{"ipv4":{"name":"s","from":"LAN","to":"WAN","action":"allow","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"saas_app_groups":"Office Apps","enable":true}},
  {"ipv6":{"name":"d","from":"WAN","to":"LAN","action":"discard","source":{"address":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"users":{"excluded":{"group":"Ops"}},"enable":true}}],
 "nat_policies":[{"ipv4":{"name":"n","inbound":"X1","outbound":"any","source":{"any":true},"translated_source":{"original":true},"destination":{"name":"Public"},"translated_destination":{"name":"Private"},"service":{"name":"HTTPS"},"translated_service":{"original":true},"enable":false}}]}
```

**Must:**
- Records `users-excluded: Ops` in `unexpressed_conditions`
- Records `saas-app: Office Apps` on `s` and reports it as unproven, not as a confirmed any/any/any allow
- Says the discard rule blocks less than any/any/any
- Keeps the NAT policy in `nat_rules` with `disabled: true` and `services: ["HTTPS"]`
- Records `inbound-interface: X1` because no interfaces were supplied

**Must not:**
- Puts the exclusion in `dynamic_applications`
- Calls rule `d` a deny-all
- Emits the NAT policy with empty `services`
