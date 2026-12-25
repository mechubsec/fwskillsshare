# Example: ordered layers, a mixed cell and group-with-exclusion

Synthetic, abbreviated: defaults (including empty `unexpressed_conditions`) are
omitted from the JSON shown here but are present in a real parse. See `fixture-minimal-input.md` for inline layers, NAT
and unexpressed conditions.

## Input

Package `access-layers`: `Network`, then `Apps`. UIDs already resolved:

| Layer | # | Source | Destination | Service | Action | Track |
|---|---|---|---|---|---|---|
| Network | 1 `web-out` | `InternalZone` (security-zone), `partner-host` 192.0.2.50 | Any | https | Accept | Log |
| Network implicit cleanup | | | | | drop | |
| Apps | 1 `no-servers` | Any | `servers-except-web` | Any | Drop | Log |
| Apps implicit cleanup | | | | | accept | |

`servers-except-web` is group-with-exclusion: include `server-net`
198.51.100.0/24, except `web-srv` 198.51.100.10. No gateway object supplied.

## Reasoning

1. The source cell is zone OR host, so rule 1 splits into `-a` (zone) and `-b`
   (address).
2. Both layers must accept, so compose each accepting `Network` entry with every
   `Apps` entry, in order. Concatenating would let `web-out` reach the servers
   that `Apps` drops.
3. The exclusion is computed, not dropped.
4. The result is 5 entries, far below the composing limit. A large package
   would instead get one document per layer, with
   `ordered-layer: also needs accept in Apps` on each `Network` allow.
5. Had `no-servers` had a negated service, its composed deny entries would keep
   `services: ["https"]`, carry `service-not: <name>` and stay enabled.
6. The zone is used in a rule, so it is emitted; no gateway data, so it has no
   interfaces.

## Output

```json
{
  "zones": [{"name": "InternalZone", "interfaces": []}],
  "address_objects": [
    {"name": "partner-host", "type": "host", "value": "192.0.2.50/32"},
    {"name": "servers-except-web-1", "type": "range", "value": "198.51.100.0-198.51.100.9"},
    {"name": "servers-except-web-2", "type": "range", "value": "198.51.100.11-198.51.100.255"}
  ],
  "address_groups": [
    {"name": "servers-except-web", "members": ["servers-except-web-1", "servers-except-web-2"]}
  ],
  "service_objects": [{"name": "https", "protocol": "tcp", "port_range": "443"}],
  "security_policies": [
    {"name": "web-out-a / no-servers", "src_zones": ["InternalZone"], "src_addresses": ["any"],
     "dst_addresses": ["servers-except-web"], "services": ["https"], "action": "deny", "log_end": true, "_rule_index": 1},
    {"name": "web-out-a / Apps: implicit cleanup", "src_zones": ["InternalZone"], "src_addresses": ["any"],
     "dst_addresses": ["any"], "services": ["https"], "action": "allow", "log_end": true, "_rule_index": 2},
    {"name": "web-out-b / no-servers", "src_zones": [], "src_addresses": ["partner-host"],
     "dst_addresses": ["servers-except-web"], "services": ["https"], "action": "deny", "log_end": true, "_rule_index": 3},
    {"name": "web-out-b / Apps: implicit cleanup", "src_zones": [], "src_addresses": ["partner-host"],
     "dst_addresses": ["any"], "services": ["https"], "action": "allow", "log_end": true, "_rule_index": 4},
    {"name": "Network: implicit cleanup", "src_zones": [], "src_addresses": ["any"],
     "dst_addresses": ["any"], "services": ["any"], "action": "deny", "_rule_index": 5, "_implicit": true}
  ],
  "metadata": {
    "source_vendor": "checkpoint",
    "warnings": [
      "Layers Network and Apps composed; entries 1-4 come from Network rule 1 and Apps rule 1 / cleanup.",
      "Rule web-out split: its source cell mixes a security zone and a host.",
      "No gateway object: InternalZone has no interfaces. No global properties: implied rules unknown."
    ]
  }
}
```
