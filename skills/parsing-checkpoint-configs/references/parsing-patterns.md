# Parsing patterns

## Contents

- [Sources](#sources)
- [Fail closed](#fail-closed)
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

## Fail closed

The shared schema cannot state every Check Point condition. A rule must never
look broader than it is.

**Unexpressible rule:** when any condition below applies, emit the rule with
`disabled: true`, add a warning naming rule number and reason, and copy the raw
rule to `residual_raw` (label `Other`):

- `service-negate: true` on a cell other than Any
- `vpn` other than Any
- `content` other than Any (also `content-negate`), or `service-resource` set
- action other than Accept, Drop, Reject (see below)
- destination access role; access role with a machine or remote-client
  restriction, or whose details are missing
- an object that cannot be resolved **inside a negated cell**, or as the action
- a service-other object with a `match` expression
- a parent/child or layer/layer intersection that cannot be computed
- a `time`, `install-on` or `inline-layer` case that says so below

**A disabled deny widens the policy.** When an enabled Drop or Reject rule is
forced to `disabled: true` for these reasons, also disable every later Accept
rule (cleanups included) whose source, destination and service could overlap
it. When overlap cannot be ruled out, it overlaps. Say this in the first lines
of the answer: the parsed policy permits less than the gateway may, and the
listed rules need manual review.

A rule with `enabled: false` is just `disabled: true`; it triggers none of
this. A cell that is negated Any matches nothing: disabled.

## Actions and track

| Check Point action | `action` | Notes |
|---|---|---|
| Accept | `allow` | `action-settings.limit`: bandwidth cap, warn. `enable-identity-captive-portal`: warn |
| Drop | `deny` | |
| Reject | `reset-both` | sends RST (SMG) |
| Ask, Inform | `allow`, disabled | UserCheck: the user may continue or cancel (SMG). Interactive condition |
| User Auth, Client Auth | `allow`, disabled | authentication condition |
| Inner Layer (Apply Layer) | not emitted | see Inline layers |
| unresolved / other | `deny`, disabled | never guess allow |

Track type None: `log_start: false`, `log_end: false`. Log, Detailed Log,
Extended Log: `log_end: true`, `log_start: false`. The schema cannot say "per
connection" or "per session" (TRACK: per Connection logs each connection, per
Session one log for a session), so record `per-connection`, `per-session`,
`accounting` and `alert` in one warning when anything other than
per-connection alone is set. Neither is SRX session-init/session-close.

## Cells

A cell is a **union** of its members. Schema fields are **ANDed**. So when one
cell's members belong in different fields, split the rule into one entry per
field group (same action, name suffixed `-a`, `-b`, warn):

- source: zones → `src_zones`; access roles → `source_users`; all else →
  `src_addresses`
- destination: zones → `dst_zones`; all else → `dst_addresses`
- service: services and service groups → `services`; application objects and
  groups → `applications`; URL categories → `url_categories`

Putting a role and a host in the same entry turns "role OR host" into "role
AND host". Splitting is not possible for a negated mixed cell: unexpressible.

`source-negate` → `negate_source`, `destination-negate` →
`negate_destination`. `service-negate` has no field: unexpressible.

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
| `address-range` | `range`, `...-first`-`...-last` |
| `multicast-address-range` | `range` |
| `wildcard` | `wildcard`, `address/mask` from `ipv4-address`/`ipv4-mask-wildcard`. Mask 1 bits are don't-care (SMG), not a subnet mask |
| `group` | `address_groups`; recurse |
| `dns-domain` | `fqdn` |
| `security-zone` | a zone, not an address |
| `updatable-object` | `dynamic`, `dynamic_source.kind: "feed"`, `feed_name` = `name-in-updatable-objects-repository`. Contents update on the gateway without policy install; never list members |
| `dynamic-object` | `dynamic`, kind `"tag"`. Resolved per gateway with the `dynamic_objects` command (R81.20 Dynamic Objects page) |
| `Internet` object | `dynamic`, kind `"tag"`, value `checkpoint:internet`. It means traffic to DMZ and external interfaces by topology (APPS). **Never `any`** |
| gateway, cluster, `CpmiHostCkp` and similar | `host` if it has one address, else unresolved; warn that a gateway object may stand for several interfaces |

**Domain objects** (names start with a dot). With FQDN selected
(`is-sub-domain: false`, API field; mapping to the checkbox is inferred) only
that FQDN matches: value without the dot. With it cleared the object covers the
domain and its sub-domains, resolved by reverse DNS (SMG): keep the value with
the leading dot and warn that a plain FQDN target would be narrower.

**group-with-exclusion** = `include` minus `except`. Never emit `include`
alone. If both reduce to hosts, networks and ranges, compute the difference and
emit it as `range`/`subnet` objects in a group under the original name. If
`include` is Any and it is the only member of the cell, emit `except` and
invert that cell's negate flag. Otherwise unexpressible.

**Access roles** (`show access-role`: `users`, `machines`, `networks`,
`remote-access-client`): the source role name goes to `source_users`; a
specific `networks` list also goes to `src_addresses` (AND). Networks,
users, machines: see the R81.20 Access Roles page,
<https://sc1.checkpoint.com/documents/R81.20/WebAdminGuides/EN/CP_R81.20_SecurityManagement_AdminGuide/Content/Topics-SECMG/Access-Roles.htm>

## Services and applications

| `type` | Schema |
|---|---|
| `service-tcp` / `service-udp` / `service-sctp` | protocol, `port` → `port_range`, `source-port` → `source_port`. `>N` → `(N+1)-65535`, `<N` → `1-(N-1)` (operator forms unverified; if anything else, keep verbatim and warn) |
| `service-icmp` / `service-icmp6` | `icmp` / `icmpv6`, `port_range` `type` or `type/code` |
| `service-other` | `protocol` `"ip"`, `port_range` = the `ip-protocol` number; `match` set → unexpressible |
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
- same set → that set
- neither negated: intersect by value. Hosts and networks are nested or
  disjoint, so keep each narrower member that sits inside a member of the other
  side. Intersect ports by protocol and range. Empty result → the child can
  never match: omit it and warn
- a zone on one side and addresses on the other → both (`src_zones` and
  `src_addresses` are ANDed)
- `source_users`/`schedule` present on one side → keep it; on both and
  different → unexpressible
- anything else (two negations, ranges or dynamic/FQDN objects that are not
  identical) → unexpressible

A disabled parent disables all its entries. An unexpressible parent makes all
its entries unexpressible, **including the cleanup**. Nested inline layers:
apply recursively, innermost first. A missing inline rulebase: emit one
disabled placeholder named `"<parent>: MISSING LAYER <uid>"` with the parent
match, mark the parse INCOMPLETE, apply the disabled-deny rule (assume the
layer drops), and append no cleanup.

## Ordered layers

Ordered layers are all of the package's `access-layers`, in order. A packet is
evaluated in layer 1; Drop ends it, Accept sends it to layer 2, and so on
(LAYERS). Each layer has its own implicit cleanup. **Concatenating layers is
wrong**: layer 1 accepts would hide layer 2 drops.

One layer: emit it, then its implicit cleanup.

Several layers: compose them into one first-match list. For each rule `a` of
layer 1 (implicit cleanup included): if `a` drops, emit `a`; if `a` accepts,
emit `a AND b` for each rule `b` of layer 2 in order (implicit included),
with `b`'s action, log_end true if either logs. Intersect as above; omit empty
ones. Repeat with the next layer. Name entries `a.name / b.name`.

If composing would be too large or many pairs cannot be intersected, emit one
document per layer instead, put first in each `metadata.warnings`: "Layer N of
M. An allow here is necessary, not sufficient. Do not convert." Ask before
feeding any of them to conversion.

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

`static_routes[]`: `destination` (`default` → `0.0.0.0/0`), `next_hop`,
`next_hop_type` `ip`, or `interface` with `interface` set for `logical`.
`blackhole`/`reject` routes go to `residual_raw`.

## Install On

`install-on` names the gateways that receive the rule (COLUMNS). Policy
Targets or All: no restriction. Otherwise:

- target gateway known and listed: keep
- known and not listed: `disabled: true`, warning "not installed on X". This
  one does not trigger the disabled-deny rule: the rule really is absent there
- target gateway unknown: unexpressible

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

Keep rulebase order; `_rule_index` = `rule-number`; name = rule `name`, else
`nat-<rule-number>`. Cells are single objects. `Original` in a translated
column means unchanged. `src_zones`/`dst_zones` come only from zone objects.
Any → `["any"]`.

| Row | `type` | translation |
|---|---|---|
| all translated Original | `source` | `translated_src` `{type:"no-nat",addresses:[]}` (automatic intranet rows, NATAUTO) |
| hide, translated-source | `source` | gateway → `{type:"interface",addresses:[]}`; address/range → `{type:"dynamic-ip-pool",...}` |
| static, translated-source only | `source` | `translated_src` `{type:"static",addresses:[...]}` |
| translated-destination only | `destination` | `translated_dst` `{type:"static",addresses:[...]}` |
| both | `source-and-destination` | both |

Unused `translated_src`/`translated_dst`/`translated_port` are `null`.

**Automatic rules** (`auto-generated: true`) often show the object **itself**
in the translated column (the API reference's hide example does). The real
translation is in that object's `nat-settings` (`method`, `hide-behind`
`gateway`|`ip-address`, `ipv4-address`, `ipv6-address`, `install-on`):

- `hide-behind: "gateway"` → `interface`
- otherwise use `ipv4-address` as `/32`
- an address that has no object of its own is emitted as an address object
  `anon-N-host` (description names the source object), and referenced by that
  name in `dst_addresses` or `translated_*.addresses`
- static rows: the row translating the source gives the object →
  NAT address. The inbound row is `destination`, with `dst_addresses` = the NAT
  address and `translated_dst` = the object's own address. (That the inbound
  row references the same object is inferred; if it names separate objects,
  use them as written.)
- static NAT on a network or range maps to a block whose size the settings do
  not state here: do not guess the prefix; put both rows in `residual_raw`
- `nat-settings` missing: omit the row, `residual_raw`, warn

Emit each row separately; do not merge static pairs into one bidirectional
rule.

**Not representable → omit from `nat_rules`** (the NAT schema has no
disabled flag or service match), copy to `residual_raw`, warn: disabled rows,
`original-service` not Any, translated service not Original, negated cells,
`nat64`/`nat46`/`cgnat`, unresolved objects, `install-on` excluding (or, with
no known target, naming) specific gateways. Warn that later NAT rows may look
as if they match traffic an omitted earlier row takes.

**Order and matching:** the first matching manual rule wins; a connection can
match two automatic rules, one for source and one for destination (SMG),
governed by Global Properties `nat.allow-bi-directional-nat`. The schema has
no flag: warn when it is true. Manual static NAT needs proxy ARP, which the
export does not carry (NATMAN). Emit access rule addresses as written; never
rewrite them to or from NAT addresses, and flag them for review in a migration
(targets differ on whether policy sees pre- or post-NAT addresses).
