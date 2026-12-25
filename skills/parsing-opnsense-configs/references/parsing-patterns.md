# OPNsense Parsing Patterns

## Contents

- [Evaluation order](#evaluation-order)
- [Why the reorder is equivalent](#why-the-reorder-is-equivalent)
- [Interfaces and direction](#interfaces-and-direction)
- [Address matches](#address-matches)
- [Aliases](#aliases)
- [Services](#services)
- [Actions, logging and names](#actions-logging-and-names)
- [Conditions without a field](#conditions-without-a-field)
- [Automatic rules](#automatic-rules)
- [NAT](#nat)
- [Other sections](#other-sections)
- [Warning texts](#warning-texts)

Source paths below are in https://github.com/opnsense/core/tree/26.7.11 ;
documentation is https://github.com/opnsense/docs/tree/a1507462ab4b759eefd8933174cb416acee28620/source/manual .

## Evaluation order

pf rules are registered with a priority and rendered in ascending priority
(`src/etc/inc/filter.lib.inc`, `FieldTypes/FilterRuleField.php`, `firewall.rst`
"Processing order"):

| Priority | Content |
|---|---|
| 1 | System rules: default deny, ICMPv6, port 0, CARP, sshlockout, virusprot, DHCP, block-all-IPv6 |
| 5 | Bogon and private-network blocks, anti-lockout, firewall's own outbound, IPsec `enc0` out |
| 10 | Static-route filter bypass |
| 10000 | Automatic "let out anything ... (force gw)" rules |
| 200000 | Floating rules |
| 300000 + group `sequence` | Interface group rules |
| 400000 | Single-interface rules |
| 500000 | Rules from destination NAT `pass: rule`, legacy IPsec automatic rules |

At equal priority MVC rules (sorted by `sequence`) come before legacy rules
(document order). An MVC rule whose interface does not exist is not applied
(priority 600000 in the source).

Floating, group or interface is derived, not stored, for MVC rules: zero or
several interfaces, or `interfacenot`, is floating; one interface that is a
group is a group rule; otherwise it is an interface rule.

## Why the reorder is equivalent

pf: the first matching `quick` rule wins. If no quick rule matches, the last
matching non-quick rule wins (`firewall.rst`). So in first-match form:

1. all quick rules, in evaluation order;
2. then all non-quick rules, in reverse evaluation order.

A packet hitting any quick rule gets the first such action either way. A packet
hitting none gets the last non-quick match, which is the first one in the
reversed list. The default deny, the earliest non-quick rule, ends up last.
This preserves the pass or block verdict only. Non-quick rules that set tags,
log or change state options lose those side effects: warn when present.

A non-quick rule that follows a quick rule in the result can look shadowed. It
usually is: say so as a finding, not as a parsing error.

## Interfaces and direction

- An interface without `<enable>` still gets a zone and an interface entry
  (`status: "down"`), but pf loads nothing for it (`filter.lib.inc` builds the
  map from enabled interfaces only).
- Zone = assigned interface key. `any` in `src_zones`/`dst_zones` for an
  unbound side.
- Floating with several interfaces: list them. With none: `["any"]`.
  `interfacenot`: `["any"]` and `interface-not: <names>`, because unassigned and
  dynamic interfaces (VPN) also match.
- Group: expand `members`, tag `group:<name>`.
- `direction`: `in` (default when absent in legacy rules), `out`, `any`.
  `any` produces an `in` policy (suffix ` (in)`) and an `out` one (suffix
  ` (out)`).
- `out` block and reject: `src_zones ["any"]`, `dst_zones` = interfaces,
  `unexpressed_conditions: ["direction: out"]`, same ordering as `in` rules.
  `received-on` becomes `src_zones`; `received-on-not` is a condition.
- `out` pass (user or automatic): `residual_raw`, never a policy. For each
  `out` block, add `exception: outbound pass <name>` for every user `out` pass
  that pf would let decide first on a shared interface with an overlapping match
  (a quick pass ordered before it, any quick pass if the block is non-quick, or
  a later non-quick pass over a non-quick block). If overlap is unsure, add it.
- A rule with no direction is `in`, including block-all-IPv6 and the default deny.
- `<interfaces>` entries with `<type>group</type>` are groups, not zones.

## Address matches

Resolution follows `src/opnsense/mvc/app/library/OPNsense/Firewall/Rule.php`.

| Source value | Meaning | Emit |
|---|---|---|
| `any` or empty | any | `any` (`any-ipv4` / `any-ipv6` if the rule is one family) |
| `(self)` | all firewall addresses | dynamic object `(self)`, kind `unresolved` |
| `<if>` (e.g. `lan`) | networks on that interface | object `__<if>_network` |
| `<if>ip` (e.g. `wanip`) | that interface's addresses; `wan`, `lan`, `opt<n>` only | object `<if>ip` |
| alias name | the alias | the name |
| IP, CIDR | literal | object named by the literal |
| anything else | unresolvable; pf drops the combinations using it (`Rule.php` `reader()`) | drop the value and warn; `disabled: true` if nothing survives |

`__<if>_network` and `<if>ip` are `subnet` / `host` objects when the interface
has a static address (`subnet` is the prefix length). With `dhcp`, `dhcp6`,
`pppoe`, `slaac`, `track6` or similar they are `dynamic` objects,
`dynamic_source.kind: "unresolved"`, `selector` = the object name,
`value: "unresolved:<name>"`.
Virtual IPs also belong to `<if>ip`; add them if present and warn. IPv6 rules
on an interface network also match `fe80::/10`.

`inet46` rules use `any`. pf applies inversion per element, so an inverted list
matches more than "not in the union": emit `any`, `negate_*: false` and
`source-not-any-of: <values>` (or `destination-not-any-of`). The same applies to
an inverted disabled alias, which matches everything. An inverted `any` is `any`.

## Aliases

Types in `Alias.xml`; loading behaviour in `firewall.rst`, `aliases.rst` and
`src/opnsense/scripts/filter/lib/alias/`.

| Type | Emit |
|---|---|
| `host`, `network` | one object per entry named `<alias>_<n>` (host, subnet, range, fqdn, wildcard) plus an address group `<alias>`; a single entry is one object named `<alias>` |
| entry naming another alias | group member (nesting) |
| entry starting `!` | whole alias becomes `dynamic` (kind `unresolved`), warning |
| `networkgroup` | address group of the named aliases |
| `geoip` | dynamic, `kind: "geoip"`, `selector` = country codes |
| `url`, `urltable`, `urljson` | dynamic, `kind: "feed"`, `feed_url` = URL with any credentials, query token and userinfo removed |
| `asn`, `mac`, `dynipv6host`, `authgroup`, `external`, `internal`, `interface` set | dynamic, `kind: "unresolved"`, `selector` = the entries or the name, warning |
| `port` | service group per protocol that uses it (see Services) |

Names are case-sensitive. `enabled` `0`: the table loads empty, so emit
`dynamic`, kind `unresolved`, `value: "unresolved:disabled-alias"`, add
`alias-disabled: <name>` to the rules that use it. Warn that a rule matches
nothing if the alias is the field's sole value; beside other values it only adds
no addresses. Built-in names (`bogons`, `bogonsv6`, `virusprot`, `sshlockout`,
`__<if>_network`) need no definition in the backup, but still get an object.

A disabled or empty **port** alias is loaded as `0 <> 65535`, which matches no
port (`filter.inc` `filter_generate_aliases`). A rule whose port is such an
alias does nothing: `disabled: true`, `not-loaded: empty port alias <name>`, and
a warning. Inside another port alias it only contributes no ports.

## Services

- One object per protocol and port: `<proto>-<port>`, ranges `<proto>-<a>-<b>`
  (`port_range: "a-b"`). Port aliases write ranges as `a:b`.
- `tcp/udp` gives both a `tcp-` and a `udp-` object.
- Source port: set `source_port` and append `-from-<port>` to the name;
  `port_range` `"1-65535"` when no destination port is given.
- Port alias `web_ports` used with tcp: service group `web_ports-tcp` with the
  member objects. An unused port alias goes to `residual_raw`.
- Named ports (`https`) keep the name in the object name; use the number when
  it is certain, otherwise warn.
- `icmp` and `icmpv6`: object named for the protocol, `port_range: ""`.
- Protocols the schema cannot name (`esp`, `gre`, ...): `services: ["any"]`
  and `protocol: <name>`.
- Inverted protocol or port: `["any"]` plus a condition.
- Protocol `any`: `services: ["any"]`.

## Actions, logging and names

- `pass` → `allow`, `block` → `deny`, `reject` → `reset-both` (TCP RST or ICMP
  unreachable). MVC default is `pass`.
- `log` → `log_start`. `log_end` is false.
- Name: the description; if empty, `mvc-<sequence>` or `legacy-<position>`.
  Append ` #2`, ` #3` to duplicates.
- `tags`: `origin:mvc|legacy|nat|automatic`, `quick` or `last-match`,
  `priority:<n>`, `source-position:<n>` (MVC and port forward: `sequence`;
  legacy: 1-based document position), `group:<name>`, `category:<name>`.
- `applications: []`; `description` is the source description.
- Schedules: `sched` names `schedules/schedule`. Emit a `recurring` entry with
  lower-case days and `start`/`end`. Several time ranges or month/day lists do
  not fit: keep them in `residual_raw`.
  A scheduled rule is loaded only while the schedule is active, checked at
  filter reload.

## Conditions without a field

Add `"<condition>: <value>"` to `unexpressed_conditions` for: `direction: out`,
`tcpflags1`/`2`/`any`, `icmptype`, `icmp6type`, `tagged`, `os`, `tos`, `prio`,
`max-pkt-rate-*`, `received-on-not`, `interface-not`, inverted lists,
unnameable protocols, a disabled alias, an outbound pass exception, a rule pf
does not load, and a schedule that does not fit `schedules`. Keep the rule's real `disabled` value unless pf
does not load it.

Not conditions, because they do not change which packets match: `max`,
`max-src-*`, `statetimeout`, `set-prio`, `shaper1/2`, `tag`, `allowopts`,
`nosync`, `statetype`, `gateway`, `reply-to`. Those are `residual_raw` with a
warning. `gateway` matters: the rule **policy routes**, so the routing table
does not decide the egress interface.

## Automatic rules

Source: `src/etc/inc/filter.lib.inc`. All log unless `syslog/nologdefaultpass`,
`nologdefaultblock`, `nologbogons` or `nologprivatenets` says otherwise.

Emit as policies, `_implicit: true`, in this order. None sets an address family,
so the source is `any`:

| Name | When | Match |
|---|---|---|
| `block-all-ipv6` | `OPNsense/Interfaces/settings/disableipv6` | deny, in, `any-ipv6`, quick, priority 1: emit first |
| `block-bogons-<if>` | enabled interface has `blockbogons` | deny, in, source `bogons` (dynamic), and `bogonsv6` unless IPv6 is disabled |
| `block-private-<if>` | enabled interface has `blockpriv` | deny, in, source 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 100.64.0.0/10, 169.254.0.0/16; unless IPv6 is disabled also fd00::/8, fe80::/10 |
| `anti-lockout` | unless `system/webgui/noantilockout` | pass, in, primary interface (first of `lan`, `opt<n>`, `wan` present; not loaded if it is disabled), to `(self)`, tcp web GUI port (443 for https, 80 for http, or `webgui/port`), 80 too for https unless `disablehttpredirect`, SSH port if `system/ssh/enabled` |
| `default-deny` | always, last | deny, in, any, non-quick |

Put the rest in `residual_raw` (label `Other`), naming the ones whose condition
holds: ICMPv6 (RFC 4890) passes, port 0 block, CARP, sshlockout and virusprot
blocks, DHCP client and server passes, firewall's own outbound passes, IPsec
automatic passes. These are quick passes or blocks for firewall-local traffic;
warn that they are not in the policy list. Plugins and captive portal can add
more rules that no backup shows.

With `filter/bypassstaticroutes` and enabled static routes, pf adds non-quick
inbound passes at priority 10, both ways between each routed network and the
interface's networks (`plugins.inc.d/pf.inc`). Name them in `residual_raw` and
warn.

## NAT

pf applies destination NAT before filtering, so filter rules see the
translated destination (`nat.rst`).

Every NAT rule has `services`, `disabled` and `unexpressed_conditions`:

- `services`: the pre-translation match as `"<proto>/<port>"` or
  `"<proto>/<a>-<b>"`; `tcp/udp` gives two entries; a protocol without a port is
  `"tcp/1-65535"`; a port alias is its service group. Empty only when the rule
  matches every protocol. A protocol the literal cannot name: `["any"]` plus
  `protocol: <name>`.
- Conditions: `source-port: <n>`, `source-not: <value>`,
  `destination-not: <value>` (address set to `any`), `interface-not`, `tagged`.

**Destination NAT** (`nat/rule`; `DNat.xml`): fields `interface`, `protocol`,
`source`, `destination`, `target`, `local-port`, `nordr`, `disabled`, `pass`,
`sequence`. Emit `type: "destination"`, `src_zones` = interfaces,
`dst_zones ["any"]`, `dst_addresses` = the original destination,
`translated_dst` = target object name, `translated_port` = `local-port` (a
range starts there and keeps its length) or null to keep the port. `nordr` means
exclusion: `translated_dst: null` and `no-rdr: exclusion`. No target without
`nordr`: `disabled: true` and a condition.

| `pass` | Filter effect |
|---|---|
| empty | needs a separate filter rule |
| `pass` | `rdr pass`: skips the filter rules. Unless the forward is disabled or `nordr`, emit an allow policy at the very top (`origin:nat`) from the original source to the translated target, carrying `negate_source` and every condition of the forward |
| `rule` | automatic quick pass rule at priority 500000 to the target and `local-port`; emit it as a policy tagged `origin:nat` |

An `associated-rule-id` is a leftover: the filter rule it names is ordinary.

**Source NAT**: mode `nat/outbound/mode`, empty = `automatic`.

| Mode | Manual rules (MVC, then legacy) | Automatic rules |
|---|---|---|
| `automatic` | emitted `disabled: true`, warn | yes |
| `hybrid` | yes, first | yes |
| `advanced` (Manual) | yes | no |
| `disabled` | emitted `disabled: true` | no |

Emit `type: "source"`, `dst_zones` = the interface, `translated_src:
{"type": "interface"}` for an empty target, `{"type": "no-nat"}` for `nonat`,
otherwise `"dynamic-ip-pool"` with `addresses`. Automatic rules apply on each
enabled interface that has a gateway, for IPv4 from the networks of enabled
interfaces that have **no** gateway (plus 127.0.0.0/8, legacy OpenVPN tunnel and
IPsec client pool networks): emit one
`automatic-outbound-<wan>` rule per such interface with the known static
networks, marked derived in `description`. They keep source port 500 static for
IKE; note that in `residual_raw`.

**One-to-one**: `type: "static"`, `interface` (default `wan`), `source_net` is
the internal side, `external` the public address, `destination_net` in
`dst_addresses`; `type` `nat` is one-way source NAT. **NPTv6**:
`type: "static"`, internal and external prefixes.

The anti-lockout ports are also excluded from port forwarding on the primary
interface; say so in `residual_raw`.

## Other sections

- **Interfaces**: `name` = device (`if`), `zone` = key, `ip` = address/prefix or
  null with `dhcp_client: true`, `type` `physical`, `vlan`, `lag` or `tunnel`.
- **Routes**: `staticroutes/route` (`network`, `gateway` name, `disabled` →
  residual). A gateway with `defaultgw` and a literal address is the default
  route; emit it and warn it is derived. Dynamic gateways: warning only.
- **Gateway groups, policy routing**: `residual_raw`.
- **HA**: `hasync` and CARP `virtualip/vip` (mode `carp`): `ha_config.enabled`,
  `peer_ip` = `pfsyncpeerip`, the pfsync interface in `ha_interfaces`. Never
  `password`.
- **DHCP**: one `dhcp_config` entry per enabled subnet from ISC, Kea
  (`subnets/subnet4`: `subnet`, `pools`, `option_data`) or Dnsmasq
  (`dhcp_ranges`).
- **VPN**: fill `vpn_tunnels` only from IPsec addresses, version and proposals;
  `psk` is always `"****"`. OpenVPN and WireGuard: `residual_raw` without keys.
- **Users**: `system/user` names, `source_vendor: "opnsense"`, no hashes, keys
  or OTP seeds.
- **IDS**: `security_services.idp: true` when `OPNsense/IDS/general/enabled`;
  details in `residual_raw`.
- `zone_count` counts zones; `object_count` counts address objects, address
  groups, service objects and service groups; `rule_count` counts policies.

## Warning texts

Use these, filling the brackets.

- `Rules reordered to first-match form; original position and quick state are in tags.`
- `Rule "<name>" is last-match (not quick): it applies only where no quick rule matches.`
- `Rule "<name>" policy routes through gateway <gw>.`
- `Rule "<name>" has a condition the schema cannot express: <what>=<value>.`
- `Rule "<name>" refers to unknown or disabled <alias|interface|schedule> "<x>"; that part is not loaded.`
- `Outbound pass rule "<name>" is in residual_raw, not in the policy list.`
- `Static route filter bypass adds inbound passes that are not in the policy list.`
- `Rule "<name>" filters outbound on <interface>; it applies in addition to the inbound decision.`
- `Manual NAT rule "<name>" is inactive in outbound mode <mode>.`
- `Alias "<name>" content is resolved at runtime and is not in this input.` (configured aliases only, not built-ins or macros)
- `Automatic rules are derived from settings, not read from the backup.`
- `Default route derived from gateway <name>.`
- `Input is partial: <sections> not supplied; treat them as unknown.`
- `Secrets present at <paths> were not copied. A raw backup is a full credential dump.`
