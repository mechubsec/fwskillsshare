# Parsing patterns

## Contents

- [Sources](#sources)
- [Unexpressed conditions](#unexpressed-conditions)
- [Actions and track](#actions-and-track)
- [Cells](#cells)
- [Address objects](#address-objects)
- [Services and applications](#services-and-applications)
- [Inline layers](#inline-layers)
- [Ordered layers](#ordered-layers)
- [Zones and interfaces](#zones-and-interfaces)
- [Install On](#install-on)
- [Implied rules](#implied-rules)
- [NAT](#nat)

## Sources

- API: <https://sc1.checkpoint.com/documents/latest/APIs/data/v2.2.1/dynamic/apis.json>,
  <https://sc1.checkpoint.com/documents/latest/APIs/data/v2.2.1/dynamic/examples.json>
- LAYERS: <https://sc1.checkpoint.com/documents/R81.20/WebAdminGuides/EN/CP_R81.20_SecurityManagement_AdminGuide/Content/Topics-SECMG/Ordered-Layers-and-Inline-Layers.htm>
- SMG: R81.10 Security Management Administration Guide (rule types, NAT order,
  zones, domains, wildcards, actions, UserCheck),
  <https://sc1.checkpoint.com/documents/R81.10/WebAdminGuides/EN/CP_R81.10_SecurityManagement_AdminGuide/CP_R81.10_Quantum_SecurityManagement_AdminGuide.pdf>
- COLUMNS: <https://sc1.checkpoint.com/documents/R81.20/WebAdminGuides/EN/CP_R81.20_SecurityManagement_AdminGuide/Content/Topics-SECMG/The-Columns-of-the-Access-Control-Rule-Base.htm>
- TRACK: <https://sc1.checkpoint.com/documents/R81/WebAdminGuides/EN/CP_R81_LoggingAndMonitoring_AdminGuide/Topics-LMG/Tracking-Options.htm>
- NATAUTO: <https://sc1.checkpoint.com/documents/R81/WebAdminGuides/EN/CP_R81_SecurityManagement_AdminGuide/Topics-SECMG/Working_with_Automatic_NAT_Rules.htm>
- NATMAN: <https://sc1.checkpoint.com/documents/R81/WebAdminGuides/EN/CP_R81_SecurityManagement_AdminGuide/Topics-SECMG/Working_with_Manual_NAT_Rules.htm>
- APPS: <https://sc1.checkpoint.com/documents/R81/WebAdminGuides/EN/CP_R81_SecurityManagement_AdminGuide/Topics-SECMG/Creating-Application-Control-and-URL-Filtering-Rules.htm>

## Unexpressed conditions

When a rule has a match condition the schema has no field for, keep its real
`disabled` value, make the visible fields cover **at least** everything it
matches, and add a string to `unexpressed_conditions` (see
`intermediate-schema.md`). Never disable a rule for this. `disabled: true`
means only: disabled in the source, or not installed on the gateway in question
(one exception: unresolved action, below).

| Source | Visible fields | Condition string |
|---|---|---|
| `service-negate` | `services: ["any"]`, no applications/categories | `service-not: <name>` (one per member) |
| `vpn` other than Any | as written | `vpn-community: <name>` (directional: `vpn: <names>`) |
| `content` other than Any | as written | `content: <name> (<direction>)`, or `content-not: <name>` |
| `service-resource` set | as written | `service-resource: <name>` |
| Ask, Inform | `action: allow` | `user-check: ask` / `user-check: inform` |
| User Auth, Client Auth | `action: allow` | `authentication: user-auth` / `client-auth` |
| destination access role | that role's entry: its `networks`, else `any` | `destination-access-role: <name>` |
| access role with machine or client limits, or no details | `source_users: [role]` | `access-role-machines: <name>`, `access-role-client: <name>`, `access-role-details: <name>` |
| negated access role | `any` | `source-access-role-not: <name>` |
| negated zone | zones `[]` | `source-zone-not: <name>` / `destination-zone-not: <name>` |
| negated Any (matches nothing) | `any`, negate flag false | `source-not: any` (likewise destination, service) |
| `service-other` with `match` | keep the service | `service-match: <name>` |
| unresolved UID in a service cell | `services: ["any"]` | `service-unresolved: <uid>` |
| gateway-specific `install-on`, gateway or group membership unknown | as written | `install-on: <names>` |

An unresolved UID in a source or destination cell needs no string: it becomes a
`dynamic` object with `dynamic_source.kind: "unresolved"` (below), negated or
not, plus a warning. It never becomes `any`.

A rule with conditions matches less than shown: an allow permits no more than
its fields, a deny blocks less, so a later allow may still apply. List these
rules first in the answer. An any/any/any allow with a condition is still worth
reporting: as unproven, with the condition quoted.

## Actions and track

| Check Point action | `action` | Notes |
|---|---|---|
| Accept | `allow` | `action-settings.limit`: bandwidth cap, warn. `enable-identity-captive-portal`: warn |
| Drop | `deny` | |
| Reject | `reset-both` | sends RST (SMG) |
| Ask, Inform | `allow` + condition | UserCheck: the user may continue or cancel (SMG) |
| User Auth, Client Auth | `allow` + condition | authentication |
| Inner Layer (Apply Layer) | not emitted | see Inline layers |
| unresolved / other | `deny`, `disabled: true` | see below |

An unresolved action is the one parser-forced disable. An action is not a match
condition, so `unexpressed_conditions` cannot say "unknown"; an active allow or
deny would be a guess. Warn that no conclusion holds for the traffic it
matches.

Track type None: `log_start: false`, `log_end: false`. Log, Detailed Log,
Extended Log: `log_end: true`, `log_start: false`. The schema cannot say "per
connection" or "per session" (TRACK: per Connection logs each connection, per
Session one log for a session), so record `per-connection`, `per-session`,
`accounting` and `alert` in one warning when anything other than
per-connection alone is set. Neither is SRX session-init/session-close.

## Cells

A cell is a **union** of its members. Schema fields are **ANDed**. So when one
cell's members belong in different fields, split the rule into one entry per
field group (same action, name suffixed `-a`, `-b`, warn). With more than one
mixed cell, emit every combination of their groups (2 source x 3 service = 6):

- source: zones → `src_zones`; **each access role its own entry** →
  `source_users` with only that role's networks in `src_addresses`; all else →
  `src_addresses`
- destination: zones → `dst_zones`; **each access role its own entry**; all else
  → `dst_addresses`
- service: services and service groups → `services`; application objects and
  groups → `applications`; URL categories → `url_categories`

Putting a role and a host in the same entry turns "role OR host" into "role
AND host", and two roles in one entry limit each to the other's networks. A
negated cell is not split: NOT(a OR b) is NOT a AND NOT b, so all negations
stay in one entry.

`source-negate` → `negate_source`, `destination-negate` →
`negate_destination`, true only if address members remain in that address
field. A negated cell of only zones or roles gets `false` (`any` negated matches
nothing). `service-negate` has no field: see Unexpressed conditions.

`time`: Any → `schedule: ""`. Otherwise `schedule` is the time object name
(several objects: names joined with `+`, which means any of them) and emit
`schedules[]`: `type` `"recurring"`, `days` from `recurrence.weekdays`
(lower-case full names), `start`/`end` from the single `hours-ranges` entry.
The schema holds one range and no calendar dates: for more ranges, monthly
patterns, or `start`/`end` dates, keep `schedule` set, leave the unknown keys
out, and put the whole object in `residual_raw`. A Drop rule with a schedule
blocks only part of the time; consumers must not treat it as permanent.

## Address objects

| `type` | Schema |
|---|---|
| `host` | `host`, `ipv4-address`/32 or `ipv6-address`/128 (both: two objects plus a group under the original name) |
| `network` | `subnet`, `subnet4`/`mask-length4` or `subnet6`/`mask-length6`. Mask length 0 is valid |
| `address-range` | `range`, `ipv4-address-first`-`ipv4-address-last` (or `ipv6-address-first`/`-last`) |
| `multicast-address-range` | `range` |
| `wildcard` | `wildcard`, `address/mask` from `ipv4-address`/`ipv4-mask-wildcard`. Mask 1 bits are don't-care (SMG), not a subnet mask |
| `group` | `address_groups`; recurse |
| `dns-domain` | `fqdn` |
| `security-zone` | a zone, not an address |
| `updatable-object` | `dynamic`, `dynamic_source.kind: "feed"`, `feed_name` = `name-in-updatable-objects-repository`. Contents update on the gateway without policy install; never list members |
| `dynamic-object` | `dynamic`, kind `"unresolved"`, `selector` [name]. Resolved per gateway with the `dynamic_objects` command (R81.20 Dynamic Objects page) |
| `Internet` object | `dynamic`, kind `"unresolved"`, `selector` ["Internet"]. It means traffic to DMZ and external interfaces by topology (APPS). **Never `any`** |
| gateway, cluster, `checkpoint-host`, `CpmiHostCkp` and similar | `host` if it has one address, else unresolved; warn that a gateway object may stand for several interfaces |
| unresolved UID, or any type whose members the export does not give | `dynamic`, name and value = UID or name, kind `"unresolved"`, `selector` [it] |

**Domain objects** (names start with a dot). With FQDN selected
(`is-sub-domain: false`, API field; mapping to the checkbox is inferred) only
that FQDN matches: value without the dot. With it cleared the object covers the
domain and its sub-domains, resolved by reverse DNS (SMG): keep the value with
the leading dot and warn that a plain FQDN target would be narrower.

**group-with-exclusion** = `include` minus `except`. Never emit `include`
alone. If both reduce to hosts, networks and ranges, compute the difference and
emit it as `range`/`subnet` objects in a group under the original name. If
`include` is Any and it is the only member of the cell, emit `except` and
invert that cell's negate flag. Otherwise list `include` and add
`source-exclude: <except name>` (likewise destination); in a negated cell use
`any` with negate false and `source-not: <group name>`, since negating
`include` would show less than the rule matches.

**Access roles** (`show access-role`: `users`, `machines`, `networks`,
`remote-access-client`): one entry per role in a non-negated cell (see Cells);
a negated role adds no networks. The source role name
goes to `source_users`; its own `networks`, if specific, to `src_addresses`
(AND), else `any`. Networks, users, machines: see the R81.20 Access Roles page,
<https://sc1.checkpoint.com/documents/R81.20/WebAdminGuides/EN/CP_R81.20_SecurityManagement_AdminGuide/Content/Topics-SECMG/Access-Roles.htm>

## Services and applications

| `type` | Schema |
|---|---|
| `service-tcp` / `service-udp` / `service-sctp` | protocol, `port` → `port_range`, `source-port` → `source_port`. `>N` → `(N+1)-65535`, `<N` → `1-(N-1)` (operator forms unverified; if anything else, keep verbatim and warn) |
| `service-icmp` / `service-icmp6` | `icmp` / `icmpv6`, `port_range` `type` or `type/code` |
| `service-other` | `protocol` `"ip"`, `port_range` = the `ip-protocol` number; `match` set → `service-match` condition |
| `service-group` | `service_groups`; recurse |
| `application-site`, `application-site-group` | `applications` |
| `application-site-category` | `url_categories` |

Keep predefined names (`https`, `ssh`) as the service name. Services with
other types (RPC, DCE-RPC, resources) cannot be given ports: keep the name,
warn. An application in an Accept rule matches only its recommended services,
and in a Drop rule by default any port (COLUMNS): warn on any application rule.

## Inline layers

A rule whose action is Inner Layer is a parent. Its layer is evaluated **only**
for traffic matching the parent's cells; traffic that matches the parent never
returns to the parent layer, and if no sub-rule matches, the layer's cleanup
applies (LAYERS). Do not emit the parent. In its place, in order:

1. Each child, matching `parent AND child`.
2. One entry with the parent's match and the inline layer's
   `implicit-cleanup-action` (`accept` → `allow`, `drop` → `deny`), name
   `"<parent name>: implicit cleanup"`, `_implicit: true`, both log flags
   false. Always append it, even after an explicit cleanup child. Without it,
   traffic the layer should decide falls into later outer rules.

`parent AND child`, per dimension:

- one side Any → the other side, with its negate flag
- same set, same negate flag → that set
- same set, opposite flags → never matches: omit and warn
- neither negated: intersect by value. Hosts and networks are nested or
  disjoint, so keep each narrower member that sits inside a member of the other
  side. Intersect ports by protocol and range. Only addresses or ports can
  prove a pair disjoint: omit it (and warn) only when they give an empty result
- both negated → negate the union of the two lists (exact)
- a zone on one side and addresses on the other → both (`src_zones` and
  `src_addresses` are ANDed); likewise ports and applications
- otherwise (cannot compute: one negated; non-identical applications,
  application groups, categories, wildcards, ranges or dynamic/FQDN objects;
  different zones, `source_users` or `schedule`) → keep the child's
  field (the positive one if only one side is negated) and record the other:
  `parent-source: <names>`, `parent-destination:`, `parent-service:`,
  `parent-zone:`, `parent-user:`, `parent-application:`, `parent-category:`, `parent-schedule:`, or `source-not:` /
  `destination-not:` for a dropped negation. Either side alone covers the
  intersection, so this never narrows wrongly

Every entry, **the cleanup included**, inherits the parent's
`unexpressed_conditions`; a child entry also has its own. A disabled parent
disables all its entries. Nested inline layers: apply recursively, innermost
first. A missing inline rulebase is an unresolved action: emit one entry
`"<parent>: MISSING LAYER <uid>"` with the parent match, `deny`,
`disabled: true`, condition `inline-layer-missing: <uid>`, no cleanup, and mark
the parse INCOMPLETE.

## Ordered layers

Ordered layers are all of the package's `access-layers`, in order. A packet is
evaluated in layer 1; Drop ends it, Accept sends it to layer 2, and so on
(LAYERS). Each layer has its own implicit cleanup. **Concatenating layers is
wrong**: layer 1 accepts would hide layer 2 drops.

One layer: emit it, then its implicit cleanup.

**Compose exactly** when every layer is complete and the result is small enough
to check: entries = layer 1 drops + (layer 1 accepts x layer 2 entries),
repeated per further layer. This skill's working limit is 200 entries (a
choice, not a vendor figure). A later layer that is only an accept-all adds
nothing: skip it. For each entry `a` of layer 1 (cleanup included): if `a`
drops, emit `a`; if it accepts, emit `a AND b` for each entry `b` of layer 2 in
order, with `b`'s action, conditions of both, disabled if either is, log_end
true if either logs. Intersect as above (`a` is the parent). Name entries
`a.name / b.name`.

**Over the limit, do not flatten.** Report each layer as its own document and
say first: **no permit conclusion is valid from one layer alone**. Add to every
allow entry `unexpressed_conditions`
`"ordered-layer: also needs accept in <other layers>"`, so consumers treat it
as an upper bound and never convert it as active. Drops stand on their own: a
drop in any layer is final. To answer "is X allowed", evaluate X through every
layer in order.

`place-holder` rules and Multi-Domain global layers are not composed: record
them, mark INCOMPLETE.

## Zones and interfaces

Gateways have no security zones unless an administrator assigns an interface
to a Security Zone object (SMG). **Invent none**: not from `topology`
internal/external, not from interface names. `src_zones`/`dst_zones` are `[]`
when the rule names no zone. Emit `zones[]` only for zone objects used in rules
or assigned to the supplied gateway (`interfaces[].security-zone-settings`
`specific-zone`; check `security-zone` is true). A referenced zone with no
gateway data: `interfaces: []` plus a warning.

`interfaces[]`: from the gateway object (`name`, `ipv4-address`,
`ipv4-mask-length`, IPv6 likewise) or Gaia clish; for a disagreement, prefer
clish for the member and warn. `ip` is `address/length`; `type` `vlan` for
`ethN.V` (set `vlan`, `parent_interface`, `is_subif`), `lag` for `bondN`
(`lag_members`), `loopback` for `lo`, else `physical`; `status` `down` for
`state off`. Keep anti-spoofing and topology settings in `residual_raw`.

`static_routes[]`: `name` = the CLI destination (`default` for the default
route), `destination` (`default` → `0.0.0.0/0`), `next_hop`,
`next_hop_type` `ip`, or `interface` with `interface` set for `logical`.
`blackhole`/`reject` routes go to `residual_raw`.

## Install On

`install-on` names the gateways that receive the rule (COLUMNS). Policy
Targets or All: no restriction. Otherwise expand gateway groups (recursively),
then:

- target gateway known and listed: keep
- known, not listed, and every entry resolved: `disabled: true`, warning "not installed on X"
- target gateway unknown, or any entry or group membership unresolved: keep
  enabled, condition `install-on: <name>`

## Implied rules

Global Properties add rules that the rulebase export does not contain, placed
First, Before Last, or Last (before the implicit cleanup). Order: First
implied, explicit, Before Last implied, last explicit, Last implied, implicit
cleanup (SMG). Do not synthesize their matches. Record each enabled
`show global-properties` `firewall.accept-*` setting with its `-position` in
`residual_raw` and warn that the parsed policy omits them (gateway may accept
more, e.g. control connections or ICMP). No global-properties export: warn that
implied rules are unknown.

After each composed or single layer append one `_implicit: true` entry with
that layer's `implicit-cleanup-action`, name `"<layer>: implicit cleanup"`.
Unknown action: `deny`, warn that it is assumed (R80.10+ default is Drop, SMG).

## NAT

Every row goes into `nat_rules`, in rulebase order; `_rule_index` numbers
emitted rows from 1; name = rule `name`, else `nat-<rule-number>`. Cells are
single objects. `Original` in a translated column means unchanged.
`src_zones`/`dst_zones` come only from zone objects. Any → `["any"]`.

| Row | `type` | translation |
|---|---|---|
| all translated Original | `source` | `translated_src` `{type:"no-nat",addresses:[]}` (automatic intranet rows, NATAUTO) |
| hide, translated-source | `source` | gateway → `{type:"interface",addresses:[]}`; address/range → `{type:"dynamic-ip-pool",...}` |
| static, translated-source only | `source` | `translated_src` `{type:"static",addresses:[...]}` |
| translated-destination, or only translated-service | `destination` | `translated_dst` `{type:"static",addresses:[...]}`, or `null` |
| both addresses | `source-and-destination` | both |

- `original-service` → `services` (object name; emit the object); Any → `[]`.
  Unresolved: keep the UID in `services` (never empty) and add
  `service-unresolved: <uid>`. `services` is the destination port clients
  connect to; a service's `source-port` is a condition `source-port: <port>`
- `translated-service`, a single TCP/UDP port → `translated_port` (string; its
  service object is not emitted for this use alone).
  Anything else: `null`, condition `translated-service: <name>`, raw row in
  `residual_raw`
- `enabled: false` → `disabled: true`
- a negated original cell, if a row carries one (unverified that replies do):
  `["any"]` plus `source-not:` / `destination-not:` / `service-not:`
- `install-on` → as in Install On above
- `nat64`/`nat46`/`cgnat` → condition `nat-method: <method>`, raw row also in
  `residual_raw`
- Unused `translated_src`/`translated_dst`/`translated_port` are `null`

**Automatic rules** (`auto-generated: true`) often show the object **itself**
in the translated column (the API reference's hide example does). The real
translation is in that object's `nat-settings` (`method`, `hide-behind`
`gateway`|`ip-address`, `ipv4-address`, `ipv6-address`, `install-on`):

- `hide-behind: "gateway"` → `interface`
- otherwise use `ipv4-address` as `/32`
- an address that has no object of its own is emitted as an address object
  `anon-N-host` (description names the source object), and referenced by that
  name in `dst_addresses` or `translated_*.addresses`
- static rows: the row translating the source gives the object → NAT address.
  The inbound row is `destination`, with `dst_addresses` = the NAT address and
  `translated_dst` = the object's own address. (That the inbound row references
  the same object is inferred; if it names separate objects, use them as
  written.)
- static NAT on a network or range maps to a block whose size the settings do
  not state, and missing `nat-settings` leaves the address unknown: emit the
  row with `addresses: []`, condition `translation-unknown: <object>`, and copy
  the raw row to `residual_raw`. Never guess a prefix

Emit each row separately; do not merge static pairs into one bidirectional
rule.

**Order and matching:** the first matching manual rule wins; a connection can
match two automatic rules, one for source and one for destination (SMG),
governed by Global Properties `nat.allow-bi-directional-nat`. The schema has
no flag: warn when it is true. Manual static NAT needs proxy ARP, which the
export does not carry (NATMAN). Emit access rule addresses as written; never
rewrite them to or from NAT addresses, and flag them for review in a migration
(targets differ on whether policy sees pre- or post-NAT addresses).
