# Check Point export format

## Contents

- [Sources](#sources)
- [Collecting a complete input](#collecting-a-complete-input)
- [Packaging](#packaging)
- [Response shape](#response-shape)
- [Completeness and paging](#completeness-and-paging)
- [objects-dictionary](#objects-dictionary)
- [ShowPolicyPackage archive](#showpolicypackage-archive)
- [Gaia clish](#gaia-clish)
- [Separate exports](#separate-exports)
- [Secrets](#secrets)
- [Out of scope](#out-of-scope)

## Sources

- API: Management API reference v2.2.1, <https://sc1.checkpoint.com/documents/latest/APIs/index.html>
  (machine-readable data:
  <https://sc1.checkpoint.com/documents/latest/APIs/data/v2.2.1/dynamic/apis.json> and
  <https://sc1.checkpoint.com/documents/latest/APIs/data/v2.2.1/dynamic/examples.json>).
  Older management servers offer fewer fields; check `api-server-version`.
- SPP: <https://github.com/CheckPointSW/ShowPolicyPackage> (read at commit 950b8c4).
- GAIA: R81.10 Gaia Administration Guide,
  <https://sc1.checkpoint.com/documents/R81.10/WebAdminGuides/EN/CP_R81.10_Gaia_AdminGuide/CP_R81.10_Gaia_AdminGuide.pdf>

## Collecting a complete input

The operator runs these; the parser never does. All are read-only `show`
commands. `-r true` logs `mgmt_cli` in as root on the management server
(unverified: not in the API reference data); elsewhere use a session opened with `read-only true` (API `login`) and
treat its session ID as a secret.

`limit` is 1-500 and defaults to 50 (API). Repeat every paged command with
`offset` 0, 500, 1000, ... until `to` equals `total`.

```
mgmt_cli -r true show packages details-level full limit 500 offset 0 --format json
mgmt_cli -r true show package name "PACKAGE" details-level full --format json
mgmt_cli -r true show access-rulebase uid "LAYER-UID" details-level full use-object-dictionary true dereference-group-members true limit 500 offset 0 --format json
mgmt_cli -r true show access-layer uid "LAYER-UID" details-level full --format json
mgmt_cli -r true show nat-rulebase package "PACKAGE" details-level full use-object-dictionary true dereference-group-members true limit 500 offset 0 --format json
mgmt_cli -r true show objects uids.1 "OBJECT-UID" details-level full limit 500 offset 0 --format json
mgmt_cli -r true show simple-gateway name "GATEWAY" details-level full --format json
mgmt_cli -r true show simple-cluster name "CLUSTER" details-level full limit-interfaces 500 --format json
mgmt_cli -r true show global-properties --format json
```

| Command | Needed for | If skipped |
|---|---|---|
| `show package` | ordered layers (`access-layers`, in order), `nat-policy` | cannot tell whether a layer is missing |
| `show access-rulebase` | rules; run once per ordered layer **and once per inline layer** (`inline-layer` UID) | inline rules missing |
| `show access-layer` | `implicit-cleanup-action` (often already in the dictionary) | implicit action unverified |
| `show nat-rulebase` | NAT | NAT unknown, not empty |
| `show objects` | members or settings the dictionary lacks; type-specific `show access-role`, `show group-with-exclusion`, `show time` with `details-level full` also work | unresolved references |
| `show simple-gateway` / `show simple-cluster` | interfaces, security zones. `limit-interfaces` defaults to 50 | no zones or interface topology |
| `show global-properties` | implied rules, bidirectional NAT. Takes no `details-level` or paging | implied rules unknown |

Do not use `filter`, `filter-settings` or `show-as-ranges` on rulebases: a
filtered export is partial, and `show-as-ranges true` omits the `source`,
`destination`, `service` and negate fields (API).

The API also lists `export-access-rulebase` (whole layer with inline layers).
It is not a `show` command and this skill does not require it; accept its
output if supplied.

## Packaging

The input is several responses. Accept any of: separate files; one JSON object
keyed by command name, each value a response or an array of responses (pages,
layers); a single bare response (partial parse); or an SPP archive. Gaia text
may follow the JSON.

## Response shape

`show-access-rulebase`: `uid`, `name`, `from`, `to`, `total`, `rulebase`,
`objects-dictionary`. `rulebase` holds `access-section` objects (with their own
`from`, `to`, nested `rulebase`) and `access-rule` objects outside any section.
Accept `section` and `rule` as the same two types.
Rule fields (API): `rule-number`, `name`, `uid`, `enabled`, `source`,
`source-negate`, `destination`, `destination-negate`, `service`,
`service-negate`, `service-resource`, `vpn`, `content`, `content-negate`,
`content-direction`, `time`, `action`, `action-settings`, `inline-layer`,
`install-on`, `track` (`type`, `per-session`, `per-connection`, `accounting`,
`alert`, `enable-firewall-session`), `user-check`, `comments`. Older replies
name `content` `data`. With `use-object-dictionary true` cells are UID strings;
otherwise they can be inline objects. Accept both.

`show-nat-rulebase`: same envelope. Sections are `nat-section` and rules
`nat-rule`; the reference's example uses `section` and `rule`. Accept both.
Rule fields: `rule-number`, `enabled`, `auto-generated`, `method`
(`static`, `hide`, `nat64`, `nat46`, `cgnat`), `original-source`,
`original-destination`, `original-service`, `translated-source`,
`translated-destination`, `translated-service`, `install-on`.

## Completeness and paging

A rulebase is complete only if all of these hold. Otherwise say **INCOMPLETE**
in the first line of the answer, list the gaps in `metadata.warnings`, and do
not claim shadowing, unused-object, or default-deny conclusions.

1. Pages for one UID cover 1 through `total` with no gap (`from`/`to`), with
   the same `total` on each page. That `total`, `from` and `to` count rules and
   not sections is **unverified** (the reference says "elements"); if the
   numbers only fit when sections are counted, report that.
2. Rule numbers are contiguous from 1 through `total` (inline layers number and
   count separately).
3. Every `inline-layer` UID has its own rulebase.
4. Every package `access-layers` entry has a rulebase.

The reply for an empty rulebase is **unverified** (expected `total: 0`, with
`from`/`to` possibly absent). Accept it as empty only if `total` is 0; a
missing `total` is incomplete, not empty.

A section cut by a page boundary reappears with the same `uid`: merge it, as
SPP does. A missing page at the end removes the cleanup rule, so never
synthesize "what the rest probably was". The layer implicit cleanup entry you
append does not stand in for missing rules.

## objects-dictionary

Map `uid` to object. Union the dictionaries of every page and response.
Entries reference other objects by UID (group `members`, group-with-exclusion
`include`/`except`, access-role `users`/`networks`/`machines`, `tags`,
`nat-settings` `install-on`), or nest them inline: resolve recursively and
guard against cycles. A UID that resolves nowhere is **unresolved**: keep the
UID string as the name, warn, and never replace it with `any`.

Resolve by `type`, not by display name, for built-ins:

| Object | Recognized by |
|---|---|
| Any | name `Any`, type `CpmiAnyObject` (`None`, `All Users` share the type: check the name) |
| Accept, Drop, Reject, Ask, Inform, auth actions | type `RulebaseAction`, by name |
| Apply Layer | action object named `Inner Layer`, type `Global` |
| Policy Targets, Original | type `Global` |
| Log, None, Detailed Log, Extended Log | type `Track` (or `Global` in some replies) |

## ShowPolicyPackage archive

A `.tar.gz` of HTML and JSON (SPP README). From SPP source: each layer is
`LAYERNAME-DOMAIN.json` (a bare array of rulebase items, sections followed by
their rules as siblings, inline layers in their own files), NAT is
`PACKAGE_NAT-DOMAIN.json`, and objects are `PACKAGE_objects.json`; unsafe
filename characters become `_`. There is no `from`/`to`/`total`, so a truncated
layer looks complete: **completeness cannot be proven from the files alone**.
Ask for the `show_package-*.elg` log. Without a log free of errors, mark the
parse INCOMPLETE and make no default-deny claim. Also check rule numbers, and
treat an empty layer file as a failed export, not an empty policy. Global properties, gateway
interfaces and Gaia data are not in these JSON files.

## Gaia clish

Interfaces and routes live on the gateway, not in the rulebase. `show
configuration` prints them as `set` commands (GAIA):

```
set hostname NAME
set interface eth1 ipv4-address 192.0.2.1 mask-length 24
set interface eth1 ipv6-address 2001:db8::1 mask-length 64
set interface eth1 state on
set interface eth1 comments "LAN"
add interface eth1 vlan 100
add bonding group 1
add bonding group 1 interface eth2
set static-route default nexthop gateway address 203.0.113.1 on
set static-route 198.51.100.0/24 nexthop gateway logical eth2 on
set static-route 198.51.100.0/24 nexthop blackhole
```

`subnet-mask A.B.C.D` may replace `mask-length`. A `nexthop ... off` or
`static-route ... off` line is not an active route. Cluster virtual IPs come
from `show simple-cluster`, not from one member's clish.

## Separate exports

Not part of the access or NAT rulebase. Parse none of these here; record what
was supplied in `residual_raw` and say what was not.

| Feature | Commands |
|---|---|
| Threat Prevention | `show threat-layers`, `show threat-rulebase` |
| HTTPS Inspection | `show https-layers`, `show https-rulebase` |
| VPN communities | `show vpn-communities-star`, `show vpn-communities-meshed`, `show vpn-communities-remote-access` |

## Secrets

One rule, in output and `residual_raw` alike: **mask the value with `"****"`
(never a part of it), keep the line, warn.** Known places, not exhaustive: VPN
community `shared-secrets` (API, `show vpn-community-*`); session IDs, API keys
and login output; SIC one-time passwords; certificates' private keys; in Gaia
`set user ... password-hash` and `newpass`, `set expert-password-hash`,
`add|set snmp community`, `add|set snmp traps receiver ... community`, SNMPv3
`auth-pass-phrase`/`privacy-pass-phrase`, PPPoE `password` and
`password_hash`, AAA/TACACS/RADIUS secrets, routing and VRRP keys. Also mask the
value of any key named like password, secret, community, passphrase or key.

## Out of scope

R77.x and older, and raw management database files (`objects_5_0.C`,
`rulebases_5_0.fws`, `*.def`): not an API export, different format. Refuse and
ask for R80+ `show` output. Do not guess at `.C` syntax. Also out: binary
`export-management` archives, screenshots, CSV or PDF exports from
SmartConsole, and Multi-Domain global/assigned layer composition (partial: see
parsing-patterns.md).
