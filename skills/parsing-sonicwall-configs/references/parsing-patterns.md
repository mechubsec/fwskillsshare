# SonicWall Parsing Patterns

## Contents

- [Zones and interfaces](#zones-and-interfaces)
- [Objects](#objects)
- [Access rules](#access-rules)
- [NAT policies](#nat-policies)
- [Routes, VPN, HA](#routes-vpn-ha)
- [Metadata](#metadata)
- [Sources](#sources)

Field names below are the API names; CLI keywords are the same words with `-`.

## Zones and interfaces

- `zones[]`: `name`; `interfaces` from each interface's `ip_assignment.zone`;
  `zone_type: "layer3"`. Security type, interface trust, auto-generate flags and
  zone service booleans go to `metadata.zone_settings.<zone>`.
- `host_inbound.system_services`: union of the management flags
  (`https`, `ssh`, `ping`, `snmp`, `http`) of the zone's interfaces. Management
  is per interface: record it in `metadata.interface_management` and warn when
  interfaces in one zone differ, because the union overstates some of them.
  Keep any `*_source` restriction there too. `system.mgmt_services` is the
  same union across all interfaces.
- `interfaces[]`: `name` (`X0`, or `X0:V100` for a VLAN subinterface, the
  parser's own label), `ip` in CIDR, `vlan`, `status` from `shutdown_port`.
  A subinterface is `type: "vlan"`, `is_subif: true`, `parent_interface: "X0"`,
  and `Xn` built-ins refer to the parent only. A `portshield` interface belongs
  to the named parent; record it in `description`.
- Default trust order: Trusted allows to all lower zones; Public (DMZ) reaches
  WAN but not LAN; nothing enters from Untrusted without a rule ([Objects]).
  Administrators can change all of it, so use this only to word warnings.
- Interface trust creates an allow rule between a zone's own addresses
  ([Objects]). If `interface_trust` is true and no intra-zone rule is present,
  warn; do not invent the rule.

## Objects

| Source | `type` | `value` |
|---|---|---|
| `host` | `host` | `/32` or `/128` |
| `network` | `subnet` | CIDR; non-contiguous mask → `wildcard` `addr/inverse-mask` |
| `range` | `range` | `begin-end` |
| `fqdn` | `fqdn` | domain, `*.` kept |
| `mac` | `dynamic`, `kind: "unresolved"` | `sonicwall-mac:<address>` |
| dynamic external objects/groups | `dynamic`, `kind: "feed"` | name |
| unresolved built-in | `dynamic`, `kind: "unresolved"` | `sonicwall-unresolved:<name>` |

`ip_version` is `v4` or `v6` from the `ipv4`/`ipv6` wrapper, and `any` for MAC,
FQDN and unresolved objects.

- The object's zone goes to `tags` as `zone:<name>`.
- Unresolved built-ins and MAC objects use `dynamic_source.kind: "unresolved"`
  with the name or MAC in `selector`, plus a warning.
- Built-ins that may be derived from supplied interfaces: `Xn IP` (interface
  address), `Xn Subnet` (its connected network), `Xn Default Gateway` (its
  static gateway). `Xn Subnet` covers the primary subnet only: if the interface
  has `secondary` addressing, or a published static ARP entry adds a secondary
  subnet on it ([System]), leave it unresolved and warn. Emit an object only for a built-in named in an emitted
  address field; `Xn IP` used as translated source and a gateway used by a
  route need none. Tag derived and unresolved built-ins `builtin`. Zone-wide and aggregate names
  (`LAN Subnets`, `WAN Interface IP`, `WAN Primary IP`, `All X1 Management IP`,
  `Firewalled Subnets`, ...) stay unresolved unless the export defines them,
  since membership depends on secondary addresses, static ARP and failover
  state that the input may not show.
- Groups: `members` are names, nested groups included. A missing member stays
  listed and is warned.
- Services: `tcp`/`udp` `begin`/`end` → `port_range` `"443"` or `"80-90"`.
  `icmp`/`icmpv6`/`igmp` → `protocol` with the type name in `description`
  (`igmp` → `protocol: "2"`). `custom` N → `protocol: "N"`; `gre` `47`,
  `esp` `50`, `ah` `51`, `6over4` `41`, `eigrp` `88`, `ospf` `89`, `pim` `103`,
  `l2tp` `115` ([IANA]), `ipcomp` `108`, with `port_range: ""`. Never `ip`/`any`
  for one protocol.
- A referenced service the export does not define stays as a name with a
  warning. Default service objects can have their ports edited ([Objects]), so
  never fill in the well-known port.
- Schedules: one recurring entry → `{name, type: "recurring", days, start, end}`.
  Several windows, `once` or `mixed` → `{name, type}` only (no `days`/`start`/
  `end`), detail in `residual_raw`, warn, and add `schedule: see residual_raw`
  to the `unexpressed_conditions` of each rule using it.

## Access rules

| Source | Schema |
|---|---|
| `from`, `to` | `src_zones`, `dst_zones` |
| `source.address`, `destination.address` | `src_addresses`, `dst_addresses`; `{any:true}` → `["any"]` (absent: see below) |
| `service` | `services` |
| `action` | `allow`→`allow`, `deny`→`reset-both`, `discard`→`drop` ([Actions]) |
| `enable` false | `disabled: true` |
| `logging` | `log_end` |
| `comment` | `description` |
| `priority` | `metadata.priority`: the manual number; `"auto"` (`auto`, or priority 0); `"end"`; `null` if not supplied |
| `reflexive` true | `metadata.reflexive: true`; warn that the reverse-direction rule may exist on the device but not in the export. Do not synthesize it |
| `users.included` `name`/`group` | `source_users`; `guests`/`administrator` keep that word; `all` → `[]` |
| `schedule.name` | `schedule`; `always_on` → `""`; inline `days` → text `days HH:MM-HH:MM` |

- `name`: the rule name, else `<from>-<to>-<priority or position>`. Names need
  not be unique across pairs.
- Emit pairs in first-seen order, IPv4 before IPv6. Inside a pair: manual
  priority ascending, then `auto` and not-supplied in export order, then `end`
  in export order (it asks for the end of the table), with a warning that the
  non-manual positions are unconfirmed. In a pair that mixes manual with other
  priorities the relative order is undefined: draw no shadowing conclusion that
  involves a non-manual rule. `_rule_index` numbers the emitted list from 1; it
  is not a cross-pair evaluation order. Put `family` in the rule's `metadata`.
- `unexpressed_conditions` strings, one per condition:
  `geo-ip: <filter enabled|block XX|block unknown>`, `botnet-filter: enabled`,
  `ioc-ip: filter enabled` (`ioc_ip_address.enable`), `ioc-block-file: <name>`
  (each `ioc_block_file.file[]`), `saas-app: <group>` (`saas_app_groups`, 8.2.3+
  destination match ([Rules 8]); without it the rule reads as destination any),
  `source-port: <name>`, `users-excluded: <name>`,
  `packet-dissection-filter: <name>`, `icmp-type: <type>` (on every rule or NAT
  policy whose services include a type-specific ICMP, ICMPv6 or IGMP object; the
  service object carries only the protocol), `schedule: see residual_raw`. Never
  use `dynamic_applications` for these.
- Any other key on a rule or NAT policy that this mapping does not list and that
  could restrict or extend the match also becomes a condition
  (`<key>: <value>`), with a warning.
- In a partial input an absent source, destination or service is emitted as
  `["any"]` with `source: not supplied` (or `destination:`, `service:`), so the
  rule is never read as narrower, or as a confirmed any.
- A CLI inline service (`protocol TCP 443 443`) is the literal `"tcp/443"`.
  Inline CLI addresses are literals in the address list: `host` →
  `"192.0.2.10/32"` (`/128`), `network` → CIDR (a non-contiguous mask → a `wildcard` object), `range` → `"begin-end"`,
  `fqdn` → the domain. Inline `mac` → an unresolved object named
  `sonicwall-mac:<address>`, referenced by that name. The same applies to NAT.
- `dpi`, `dpi_ssl`, `connection_limit`, `max_connections`, `management`,
  `auto_rule` and the handling settings (bandwidth, QoS, CoS, timeouts,
  H.323, SIP, flow reporting, packet monitoring, SSO/SAML login,
  ticket) → the rule's `metadata`; `auto_rule` also tags `auto-added`. They do
  not narrow the match. An allow rule with `fragments` off adds the condition
  `fragments: not allowed`. `_implicit` stays false for rules read from input.
- Priority source: rules are tabled per zone pair; auto priority puts the most
  specific first ([Rules 7]). That a lower number is evaluated first is stated
  for Policy Mode and Content Filter rules ([Rules 8 Policy], [Rules 8]) and is
  **unverified** for Classic access rules: state that, and compare with the
  device's access rule table.

## NAT policies

- `inbound`/`outbound` are interfaces. `src_zones`/`dst_zones` = that
  interface's zone, `["any"]` for Any or when the zone is unknown. Add
  `inbound-interface: <X>` or `outbound-interface: <X>` to
  `unexpressed_conditions` unless the interface is Any or the supplied
  interfaces show it is the only one in that zone. Keep the names in
  `description` as `inbound=X1 outbound=any`.
- `source`, `destination` → `src_addresses`, `dst_addresses`.
- `type`: source translated → `source`; destination → `destination`; both →
  `source-and-destination`; neither → `source` with
  `translated_src: {"type":"no-nat","addresses":[]}`. A one-to-one pair stays as
  the policies written; do not merge into `static`.
- `translated_src`: `Xn IP` of the outbound interface → `interface`; a host →
  `static`; a range, network or group → `dynamic-ip-pool`; original → null.
  For `static` and `dynamic-ip-pool`, `addresses` is `[<object or group name>]`
  (or the CLI literal); for `interface` and `no-nat` it is `[]`.
  `translated_dst`: object name or null. `translated_port`: translated service
  name or null.
- `service` → `services` (object or group name, or literal): the destination
  port clients connect to, before translation; any → `[]`.
  `disabled` is true when `enable` is false; the policy stays in `nat_rules`.
- Order: manual priority ascending, then auto in export order, with a warning;
  draw no shadowing conclusion involving an auto policy when both kinds exist.
  SonicOS gives the more granular policy precedence ([Rules 7]). Lower number
  first is **unverified**; compare with the device's NAT policy table.
- `reflexive: true` makes the device create a mirror policy ([Rules 7]). Do not
  synthesize it; warn if it is not in the export.
- A group translation with `nat_method` (sticky IP, round robin, block or
  symmetrical remap, random) is load balancing: record it and warn.

## Routes, VPN, HA

- A route policy with `source` any, `service` any, no `app`/`application`, no
  schedule, not SD-WAN or multi-path, one next hop → `static_routes`
  (`destination` any → `0.0.0.0/0` or `::/0`, `metric`, `interface`; gateway
  object resolved to an address). Anything else is policy routing:
  `residual_raw` label `Routing Protocols` with a warning, never a static route.
  Connected and default routes may be absent from the input.
- Site-to-site and tunnel-interface VPN → `vpn_tunnels`: `gateway.primary` →
  `remote_address`; PSK `"****"`; remote networks → `routes`.
  `ike.version` from `proposal.ike.exchange` (`ikev2`, else `ikev1`).
  `ike.proposal` = `{encryption: [..], integrity: [..], dh_group: [int],
  lifetime}` from `proposal.ike` `encryption`, `authentication`, `dh_group`,
  `lifetime`; `ipsec.proposal` has the same keys from `proposal.ipsec`
  `encryption`, `authentication`, `perfect_forward_secrecy.dh_group` (`[]` if
  absent), `lifetime`; `ipsec.mode: "tunnel"`. IKE values are strings, IPsec
  values are boolean keys ([API description]). Names, with `-` or `_`:
  `triple-des`→`3des`, `aes-N`→`aes-N`, `aes-gcm16-N`→`aes-N-gcm`,
  `sha-1`→`sha1`, `sha-256`→`sha256`. The local network, protocol and enabled state have
  no field: put them in `residual_raw` label `VPN/IPsec`. Group VPN and
  provisioning policies too. Unless `suppress_auto_add_rule` is true, the policy
  adds access rules: warn if none for the VPN zone is present.
- HA: `mode.active_standby` → `active-passive`, `active_active_dpi` →
  `active-active`; `preempt`, control and data interfaces. No serial numbers
  in output.

## Metadata

`source_vendor: "sonicwall"`, `source_version` from `version.firmware_version`
or `""`, `mode` (`classic`, `policy`, `unknown`; with no version response,
infer `classic` from access rules or `policy` from `security_policies`, else
`unknown`, and warn that it was inferred), counts
(`object_count` = address objects, groups, service objects and groups after
derivation), `ha_enabled` (false only if HA input says so, otherwise omit and
warn), `zone_settings`, `interface_management`, `warnings` (strings naming the
item).

Policy Mode: normalize objects, leave `security_policies` empty, set
`rule_count: null`, put each policy in `residual_raw`, and warn that the
rulebase was not analyzed.

## Sources

[Objects]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-0-0-0-objects/sonicos-7-0-0-0-objects.pdf
[Rules 7]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-0-0-0-rules-and-policies-classic-mode/sonicos-7-0-0-0-rules-and-policies-classic-mode.pdf
[Rules 8]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos8-rules_policies_classic/sonicos8-rules_policies_classic.pdf
[Rules 8 Policy]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos8-rules_policies_policy/sonicos8-rules_policies_policy.pdf
[Actions]: https://www.sonicwall.com/support/knowledge-base/what-does-the-allow-deny-discard-do-on-an-access-rule/kA1VN0000000CBA0A2
[API description]: https://nsm-eucentral.sonicwall.com/api/docs/json/sonicos-api-swagger.json
[System]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-0-0-0-system/sonicos-7-0-0-0-system.pdf
[IANA]: https://www.iana.org/assignments/protocol-numbers/protocol-numbers.xhtml

The [Actions] article was seen only through a search summary.
