# SonicWall Input Formats

## Contents

- [Collecting a complete input](#collecting-a-complete-input)
- [API JSON](#api-json)
- [CLI text](#cli-text)
- [Settings files](#settings-files)
- [Releases and modes](#releases-and-modes)
- [Sources](#sources)

## Collecting a complete input

Collection is read-only. Enabling the API or changing admin settings is a
configuration change that needs the owner's approval. Prefer a read-only
administrator.

**CLI** (SSH or console):

```
no cli pager session
show current-config
```

`no cli pager session` only affects the current session.
`show current-config with-pending-config` adds uncommitted changes; say which was
used. `show pending-config` shows only the pending part. Source: [CLI guide].
`export current-config cli { ftp <url> | scp <url> }` sends a copy off the box;
that is an outbound transfer, so get approval first.

**API** (must already be enabled under Device > Settings > Administration >
SonicOS API). Log in with `POST /api/sonicos/auth`, issue only `GET`s, log out
with `DELETE /api/sonicos/auth`. Do not call `config-mode` or `config/pending`
`POST`/`DELETE`. Source: [API guide].

| Section | Path under `/api/sonicos` |
|---|---|
| Zones | `zones` |
| Interfaces | `interfaces/ipv4` |
| Address objects | `address-objects/ipv4`, `/ipv6`, `/mac`, `/fqdn` |
| Address groups | `address-groups/ipv4`, `/ipv6` |
| Services | `service-objects`, `service-groups` |
| Schedules | `schedules` |
| Access rules | `access-rules/ipv4`, `/ipv6` |
| NAT | `nat-policies/ipv4`, `/ipv6`, `/nat64` |
| Routes | `route-policies/ipv4`, `/ipv6` |

VPN (`vpn/policies/...`), HA (`high-availability/base`), `version` and
`security-policies/...` appear in SonicWall's [API description] (there prefixed
`/firewall/`, as served by NSM) but not in the 7.0 [API guide]; their on-box
paths are **unverified**. Check the firewall's own Swagger file for its release.
Whether `GET access-rules` returns default rules, returns rules in evaluation
order, or pages large tables is **unverified**: compare the count with the GUI.

## API JSON

One response per endpoint. Accept any packaging that keeps the root keys: one
object merging them, a list of `{"endpoint", "body"}` pairs, or a single
response (partial).

Collections are arrays; most items are wrapped by family:

```json
{"address_objects": [{"ipv4": {"name": "Web Server", "zone": "DMZ", "host": {"ip": "192.0.2.10"}}}]}
{"access_rules": [{"ipv4": {"from": "LAN", "to": "WAN", "action": "allow"}}]}
```

The guide also shows single objects under `access_rule`. Accept items with or
without the wrapper.

| Root | Item fields that matter |
|---|---|
| `zones[]` (no wrapper) | `name`, `security_type` (`trusted`, `public`, `untrusted`, `wireless`, `encrypted`, `sslvpn`, `management`), `interface_trust`, `auto_generate_access_rules{allow_from_to_equal, allow_to_lower, allow_from_higher, deny_from_lower}`, service booleans |
| `interfaces[].ipv4` | `name`, `vlan`, `tunnel`, `comment`, `ip_assignment{zone, mode{static{ip, netmask, gateway}\|dhcp\|...\|portshield}}`, `management{http, https, ping, snmp, ssh, *_source}`, `shutdown_port` |
| `address_objects[].ipv4\|ipv6` | `name`, `zone`, one of `host{ip}`, `range{begin,end}`, `network{subnet,mask}` |
| `address_objects[].mac\|fqdn` | `address`, `multi_homed` \| `domain`, `dns_ttl` |
| `address_groups[].ipv4\|ipv6` | `name`, `address_object{ipv4[],ipv6[],mac[],fqdn[]}`, `address_group{ipv4[],ipv6[]}`, each `{name}` |
| `service_objects[]` | `name` plus one of `tcp{begin,end}`, `udp{begin,end}`, `icmp`, `icmpv6`, `igmp`, `custom` (IP protocol number), `gre`, `esp`, `ah`, ... |
| `service_groups[]` | `name`, `service_object[{name}]`, `service_group[{name}]` |
| `access_rules[].ipv4\|ipv6` | `from`, `to`, `action`, `name`, `uuid`, `comment`, `enable`, `auto_rule`, `source{address, port}`, `destination{address}`, `service`, `schedule`, `users{included, excluded}`, `priority`, `logging`, `management`, `geo_ip_filter`, `block{country, countries}`, `botnet_filter`, `ioc_ip_address`, `ioc_block_file` ([API description]), `saas_app_groups` ([API description]), `reflexive`, `connection_limit`, `max_connections`, `dpi`, `dpi_ssl` |
| `nat_policies[].ipv4\|ipv6` | `inbound`, `outbound`, `source`, `destination`, `service`, `translated_source`, `translated_destination`, `translated_service`, `enable`, `reflexive`, `priority`, `nat_method`, `name`, `comment` |
| `schedules[]` ([API guide]) or `scheduler.schedule[]` ([API description]) | `name`, `occurs{once\|recurring\|mixed}`; `recurring.recurring[]` holds `start`, `end` and day booleans `sun`..`sat`; time string format **unverified** |
| `route_policies[].ipv4\|ipv6` | `interface`, `source`, `destination`, `service`, `gateway`, `metric`, `distance`, `type`, `schedule`, `app`, `application`, `auto_add_access_rules` |

Reference objects are `{"any": true}`, `{"name": "..."}` or `{"group": "..."}`;
translated fields use `{"original": true}` instead of `any`. Priority is
`{"auto": true}`, `{"manual": N}` ([API guide]) or `{"manual": {"value": N}}`
([API description]). Source: [API description], [API guide].

## CLI text

Commands open a sub-mode; sub-commands are indented and `exit` closes it. Match
conditions can sit on the opening line or as sub-commands of the same names.
The layout of a full `show current-config` is **unverified** beyond the guide's
excerpts, so accept both. Names with spaces are double-quoted.

```
zone <name>
    security-type { trusted | public | untrusted | wireless | sslvpn | encrypted }
    interface-trust
    auto-generate-access-rules allow-to-lower
    exit
interface X0
    ip-assignment LAN static
        ip 192.0.2.1
        netmask 255.255.255.0
        exit
    management https
    exit
address-object ipv4 "Web Server" host 192.0.2.10 zone DMZ
address-object ipv4 "HR Net" network 198.51.100.0 255.255.255.0   (or /24)
address-object ipv4 "Pool" range 192.0.2.20 192.0.2.30
address-object mac "AP" address 00:00:5E:00:53:01
address-object fqdn Allowed domain *.example.com
address-group ipv4 "Servers"
    address-object ipv4 "Web Server"
    address-group ipv4 "Other Group"
    exit
service-object "App" TCP 8443 8443
service-group "Apps"
    service-object "App"
    exit
access-rule ipv4 from LAN to WAN action allow source address name "X0 Subnet" port any service any destination address any
    priority manual 2
    exit
nat-policy ipv4 inbound X1 outbound any source any translated-source original destination name "Public" translated-destination name "Private" service name "App" translated-service original
route-policy ipv4 interface X1 metric 5 source any destination name "Remote" service any gateway host 203.0.113.1
```

Address references: `any`, `name "x"`, `group "x"`, `host`, `network`, `range`,
`fqdn`, `mac` (inline values). Services: `any`, `name`, `group`,
`protocol <p> <begin> <end>`. Access-rule sub-commands include `uuid`, `name`,
`enable`/`no enable`, `auto-rule`, `comment`, `priority { auto | end | manual N }`,
`schedule`, `users included`/`excluded`, `logging`, `management`,
`geo-ip-filter`, `block country`, `connection-limit`, `max-connections`, `dpi`,
`dpi-ssl`. `no <keyword>` means off. Source: [CLI guide].

## Settings files

The GUI **Export Configuration** writes a `.exp` preferences file meant for
re-import ([Device Settings 7]). SonicWall's knowledge base says it is base64
with `&`-separated entries and can be decoded to text ([KB exp]; seen only
through a search summary). The key names are internal and undocumented, so a
decoded file cannot be mapped to rules with confidence. Do not parse it: ask for
`show current-config` or API output. The decoded text can hold credentials.

SonicOS 8.2.3 and later can also export an AES-256-GCM encrypted `.epf` file
([Device Settings 8]). It cannot be read.

## Releases and modes

- Classic Mode: TZ, NSa, NSsp (except 15700) and NSv. Policy Mode: NSv and
  NSsp 15700 ([About 7.1]). Policy Mode signs: `security_policies`,
  application/URL/country conditions on rules.
- SonicOS 8: zone types, interface trust, most-specific-first auto ordering and
  NAT precedence read the same in the 8 guides ([Rules 8]). No SonicOS 8 API or
  CLI reference was retrieved: field shapes are **unverified**.
- SonicOS 6.5: no 6.5 API or CLI reference was retrieved. **Unverified**
  throughout; expect CLI differences and warn.

## Sources

Retrieved 2026-12-24.

[API description]: https://nsm-eucentral.sonicwall.com/api/docs/json/sonicos-api-swagger.json
[API guide]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-0-0-0-api/sonicos-7-0-0-0-api.pdf
[CLI guide]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicosx-7-command-line-interface-reference-guide/sonicosx-7-command-line-interface-reference-guide.pdf
[Device Settings 7]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-0-0-0-device_settings/sonicos-7-0-0-0-device_settings.pdf
[Device Settings 8]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos8-device-settings/sonicos8-device-settings.pdf
[About 7.1]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos-7-1-about/sonicos-7-1-about.pdf
[Rules 8]: https://assets-cms.sonicwall.com/technical-documentation/pdf/sonicos8-rules_policies_classic/sonicos8-rules_policies_classic.pdf
[KB exp]: https://www.sonicwall.com/support/knowledge-base/how-to-get-the-configurations-of-the-firewall-based-on-the-exporting-exp-settings-file/170503330364045
