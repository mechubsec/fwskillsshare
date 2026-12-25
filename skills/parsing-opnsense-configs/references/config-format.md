# OPNsense Input Formats

## Contents

- [Evidence and versions](#evidence-and-versions)
- [Format detection](#format-detection)
- [config.xml layout](#configxml-layout)
- [Release differences](#release-differences)
- [REST API and MCP output](#rest-api-and-mcp-output)
- [Obtaining a complete input](#obtaining-a-complete-input)
- [Not verified](#not-verified)

## Evidence and versions

Read at OPNsense core tag `26.7.11`
(`https://github.com/opnsense/core/tree/26.7.11`) and docs commit
`a1507462ab4b759eefd8933174cb416acee28620`. Below, `core:` means
`https://github.com/opnsense/core/blob/26.7.11/` and `docs:` means
`https://github.com/opnsense/docs/blob/a1507462ab4b759eefd8933174cb416acee28620/source/`.

| Claim area | Source |
|---|---|
| Root element, defaults | core:src/etc/config.xml.sample, core:src/opnsense/mvc/app/library/OPNsense/Core/Config.php |
| MVC filter, source NAT, 1:1, NPTv6 | core:src/opnsense/mvc/app/models/OPNsense/Firewall/Filter.xml |
| Destination NAT | core:src/opnsense/mvc/app/models/OPNsense/Firewall/DNat.xml |
| Aliases, categories | core:src/opnsense/mvc/app/models/OPNsense/Firewall/Alias.xml, Category.xml |
| Priority and ordering | core:src/opnsense/mvc/app/models/OPNsense/Firewall/FieldTypes/FilterRuleField.php, core:src/etc/inc/filter.lib.inc, core:src/etc/inc/plugins.inc.d/pf.inc, docs:manual/firewall.rst |
| Legacy rule semantics, macros | core:src/etc/inc/filter.lib.inc, core:src/opnsense/mvc/app/library/OPNsense/Firewall/Rule.php, FilterRule.php |
| Migrations | core:src/opnsense/mvc/app/models/OPNsense/Firewall/Migrations/ |
| Release changes | docs:releases/CE_26.1.rst, docs:releases/CE_26.7.rst |
| Backup format | core:src/opnsense/mvc/app/library/OPNsense/Backup/Base.php |

## Format detection

| Input | Detect by |
|---|---|
| OPNsense backup | XML document element `<opnsense>` |
| pfSense backup (unsupported) | XML document element `<pfsense>` (`xml_rootobj` in https://github.com/pfsense/pfsense/blob/9363ac5b8651a1c7a333180425ce7719070f95f9/src/etc/inc/globals.inc) |
| Encrypted backup | Text starting `---- BEGIN config.xml ----` with `Cipher:`, `PBKDF2:` and `Hash:` lines |
| API search response | JSON with `rows`, `rowCount`, `total`, `current`; filter rows carry `source_net`, `destination_net`, `sort_order` |
| MCP output | The API shape above under a `list_opnsense_*` tool result |

Do not decide by file name or by shared section names: pfSense and OPNsense
both have `<filter>`, `<nat>`, `<interfaces>` and `<aliases>`.

## config.xml layout

All paths are under `<opnsense>`.

| Content | Path |
|---|---|
| Hostname, domain, DNS, admin users | `system/hostname`, `domain`, `dnsserver`, `user` |
| Interfaces | `interfaces/<name>` (`enable`, `if`, `descr`, `ipaddr`, `subnet`, `ipaddrv6`, `subnetv6`, `blockpriv`, `blockbogons`, `mtu`) |
| Interface groups | `ifgroups/ifgroupentry` (`ifname`, `members`, `sequence`, `descr`) |
| Aliases | `OPNsense/Firewall/Alias/aliases/alias` |
| Categories | `OPNsense/Firewall/Category/categories/category` |
| MVC filter rules | `OPNsense/Firewall/Filter/rules/rule` |
| Legacy filter rules | `filter/rule` |
| Source NAT (MVC) | `OPNsense/Firewall/Filter/snatrules/rule` |
| Outbound NAT mode, legacy rules | `nat/outbound/mode`, `nat/outbound/rule` |
| Destination NAT | `nat/rule` |
| One-to-one, NPTv6 | `OPNsense/Firewall/Filter/onetoone/rule`, `npt/rule` |
| Gateways, gateway groups | `OPNsense/Gateways/gateway_item`, `gateways/gateway_group` |
| Static routes | `staticroutes/route` |
| VLANs, LAGGs, virtual IPs | `vlans/vlan`, `laggs/lagg`, `virtualip/vip` |
| HA sync | `hasync` |
| Schedules | `schedules/schedule` |
| DHCP | `dhcpd`, `dhcpdv6` (ISC), `OPNsense/Kea`, `dnsmasq` |
| IDS, Unbound | `OPNsense/IDS`, `OPNsense/unboundplus` |
| VPN | `OPNsense/Swanctl`, `OPNsense/IPsec`, `ipsec`, `OPNsense/OpenVPN`, `openvpn`, `OPNsense/wireguard` |

Field notes:

- Booleans in MVC nodes are `0`/`1`. Many legacy flags are presence flags
  (`<disabled/>`, `<enable/>`).
- MVC list fields (`interface`, `source_net`, `categories`) are
  comma-separated. Alias `content` is newline-separated.
- Legacy rule endpoints are `source`/`destination` with `any`, `network`
  (an interface macro) or `address` (literal or alias), plus `not` and `port`.
  MVC uses flat `source_net`, `source_not`, `source_port` and the destination
  equivalents.
- Legacy action is `type`; MVC action is `action`. Legacy `floating` is `yes`.

## Release differences

| Release | Change |
|---|---|
| 26.1 | New rules GUI for MVC rules; port forwards became "Destination NAT" (still stored under `nat/rule`); rule associations removed, old associated filter rules stay as ordinary rules. |
| 26.7 | Rules default to MVC; the legacy rules pages moved to plugin `os-firewall-legacy`. Legacy rules in `filter/rule` still take effect with or without the plugin (docs:releases/CE_26.7.rst). |

So a current backup can hold both kinds. `nat/onetoone` or `nat/npt` elements
belong to a configuration that predates the migration to `Filter/onetoone` and
`Filter/npt`. Very old MVC rules may sit under `OPNsense/Firewall/FilterRule`.

## REST API and MCP output

| Endpoint | Gives |
|---|---|
| `/api/firewall/filter/search_rule` | MVC, legacy and automatic filter rules (25.1 and later; older releases return MVC only, silently) |
| `/api/firewall/alias/search_item` | Aliases |
| `/api/firewall/source_nat/search_rule` | MVC source NAT only |
| `/api/firewall/d_nat/search_rule` | Destination NAT |
| `/api/firewall/one_to_one/search_rule`, `npt/search_rule` | One-to-one, NPTv6 |
| `/api/routes/routes/search_route` | Static routes |
| `/api/interfaces/overview/interfacesInfo` | Interfaces |

Reading API rows:

- Check `rowCount` against `total`. Fewer rows than `total` means a partial
  page; ask for the rest.
- `sort_order` is `<priority group>.<sequence>`; keep that order as the source
  order, then apply the reorder in `parsing-patterns.md`.
- **Origin.** Rows without `legacy` are MVC rules. `legacy: true` covers both legacy
  user rules and automatic rules, and `is_automatic` does not separate them: it is
  true for any legacy rule without an `updated` timestamp, such as one written by a
  script (core:src/opnsense/scripts/filter/list_non_mvc_rules.php). A legacy **user**
  rule has a `seq` key, and its `ref` is `ui/firewall/migration` or starts with
  `firewall_rules_edit.php?if=` (core:src/etc/inc/filter.lib.inc). Never drop such a
  row as automatic.
- An empty `action` means pass (FilterRule.php, `parseType`); seen on the automatic
  DHCP server rules.
- A missing or null `quick` means the pf default (quick). The default deny and the
  "let out anything from firewall host itself" rows have `quick: false`.
- Destination NAT rows use dotted keys (`source.network`, `destination.port`,
  `local-port`) and `disabled` instead of `enabled`. Automatic rows with `nordr: "1"`
  are the anti-lockout exemptions. Drop the `audit` and `created` values: they are
  base64 and hold user names.
- `%`-prefixed keys are display labels. Use the plain key for values, and note
  that legacy rows can carry labels (for example an interface description) in
  some fields. Map them back only when the mapping is unambiguous.
- MCP tools may redact and paginate. `list_opnsense_firewall_rules` also
  reports `coverage`; anything but complete means legacy rules may be missing.

## Obtaining a complete input

All read-only:

1. **Configuration backup** (System > Configuration > Backups, without
   encryption), or `GET /api/core/backup/download/this`. Complete for
   configuration. It is a full credential dump: handle accordingly.
2. **Effective ruleset**, to confirm ordering and automatic rules:
   `pfctl -sr` and `pfctl -sn`, or `/tmp/rules.debug` (docs:manual/firewall.rst).
3. **API searches** for the sections above, every page.

## Not verified

Checked on one lab firewall only (26.7.5, read-only): the API row shapes above for
filter, alias and NAT rows, MVC before legacy order inside one priority group, and
the backup paths for interfaces, legacy and MVC rules, port forwards, source NAT and
aliases. Unverified: the element names of legacy gateways (`gateways/gateway_item`), pf order
between MVC rules that share a `sequence`, plugin configuration paths not
listed, and every release older than 25.7.
