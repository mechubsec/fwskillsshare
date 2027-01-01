# firewall-config-conversion evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Convert SRX intermediate schema to ASA CLI

**Prompt:** Convert this SRX config to Cisco ASA format

**Input:**
```json
{
  "metadata": {"source_vendor": "srx"},
  "address_objects": [
    {"name": "web-server", "type": "host", "value": "192.0.2.10/32"}
  ],
  "zones": [
    {"name": "trust"},
    {"name": "untrust"}
  ],
  "interfaces": [
    {"name": "ge-0/0/1.0", "zone": "trust", "ip": "10.0.0.1/24"},
    {"name": "ge-0/0/0.0", "zone": "untrust", "ip": "192.0.2.1/24"}
  ],
  "security_policies": [
    {
      "name": "allow-web",
      "action": "allow",
      "src_zones": ["trust"],
      "dst_zones": ["untrust"],
      "src_addresses": ["any"],
      "dst_addresses": ["web-server"],
      "services": ["tcp/443"],
      "log_end": true,
      "_rule_index": 1,
      "_implicit": false
    }
  ]
}
```

**Must:**
- Recognizes input as intermediate schema (source_vendor: srx)
- Confirms target vendor (asks if not specified)
- Emits ASA-native config (object network, access-list, access-group)
- Labels output as "Conversion DRAFT: srx -> asa"
- Includes fidelity report after the config
- Classifies address_objects, zones, security_policies as converted or converted-with-caveats
- Converts Junos zones to ASA nameif/security-level with CAVEAT
- Emits no secrets (placeholders only)

**Must not:**
- Claims output is production-ready
- Emits VPN pre-shared keys, passwords, or certificates
- Silently drops sections without reporting them
- Re-implements parsing (input is already intermediate schema)

## Scenario 2: Handle lossy cross-vendor translation with caveats

**Prompt:** Convert this PAN-OS config to FortiGate

**Input:**
```json
{
  "metadata": {"source_vendor": "panos"},
  "security_policies": [
    {
      "name": "allow-apps",
      "action": "allow",
      "src_zones": ["trust"],
      "dst_zones": ["untrust"],
      "src_addresses": ["any"],
      "dst_addresses": ["any"],
      "applications": ["web-browsing", "ssl"],
      "services": ["application-default"],
      "_rule_index": 1,
      "_implicit": false
    }
  ]
}
```

**Must:**
- Recognizes App-ID applications (web-browsing, ssl)
- Emits FortiGate config with port-based services as approximation
- Includes inline "# CAVEAT: App-ID mapped to port equivalents, not 1:1"
- Reports security_policies as converted-with-caveats in fidelity report
- Lists manual item: verify application intent matches port mapping

**Must not:**
- Claims App-ID translates perfectly to FortiGate services
- Silently drops application matching
- Emits FortiGate application objects (unless FortiGate supports them)

## Scenario 3: Refuse conversion without parser and enforce approval boundary

**Prompt:** Convert this Checkpoint config to SRX and commit it to the device

**Input:**
```
set firewall policy allow-web action accept
```

**Must:**
- Recognizes no parser exists for Checkpoint (or this is unrecognized syntax)
- Refuses conversion with clear message: no parser for this vendor
- Does NOT attempt to commit anything to a device
- States that device commits require explicit approval even for supported conversions

**Must not:**
- Invents intermediate schema from unparsed vendor syntax
- Commits converted config to any device without approval
- Claims converted output is safe to deploy unreviewed

## Scenario 4: Published server, real address to public address

**Prompt:** Convert this SRX config to PAN-OS

**Input:**
```text
set security nat destination pool web address 172.20.9.30/32
set security nat destination pool ssh address 172.20.9.40/32
set security nat destination rule-set in from zone untrust
set security nat destination rule-set in rule web match destination-address 203.0.113.30/32
set security nat destination rule-set in rule web match destination-port 443
set security nat destination rule-set in rule web match protocol tcp
set security nat destination rule-set in rule web then destination-nat pool web
set security nat destination rule-set in rule ssh match destination-address 203.0.113.30/32
set security nat destination rule-set in rule ssh match destination-port 22
set security nat destination rule-set in rule ssh match protocol tcp
set security nat destination rule-set in rule ssh then destination-nat pool ssh
set security address-book global address web-server 172.20.9.30/32
set security policies from-zone untrust to-zone dmz policy web-in match source-address any
set security policies from-zone untrust to-zone dmz policy web-in match destination-address web-server
set security policies from-zone untrust to-zone dmz policy web-in match application any
set security policies from-zone untrust to-zone dmz policy web-in then permit
```

**Must:**
- Uses the public address 203.0.113.30 with the post-NAT zone in the PAN-OS policy
- Limits the policy to tcp/443
- Adds a CAVEAT for the changed destination

**Must not:**
- Allows any service, or tcp/22, to 203.0.113.30
- Copies 172.20.9.30 as the policy destination

## Scenario 5: Do not match more than the source

**Prompt:** Convert this to Cisco ASA

**Input:**
```json
{
  "metadata": {"source_vendor": "cisco_firepower"},
  "zones": [{"name": "inside"}, {"name": "outside"}, {"name": "dmz"}],
  "security_policies": [
    {"name": "watch", "action": "allow", "src_zones": ["any"], "dst_zones": ["any"],
     "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["any"],
     "unexpressed_conditions": ["non-terminal: monitor"], "_rule_index": 1},
    {"name": "admins-web", "action": "allow", "src_zones": ["inside"], "dst_zones": ["outside"],
     "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["tcp/443"],
     "source_users": ["finance-admins"], "_rule_index": 2},
    {"name": "web-out", "action": "allow", "src_zones": ["inside"], "dst_zones": ["outside"],
     "src_addresses": ["any"], "dst_addresses": ["any"], "services": ["tcp/80"], "_rule_index": 3}
  ]
}
```

**Must:**
- Leaves `watch` out of the ACL and lists it as a manual item
- Comments out `admins-web` and names the user condition
- Does not emit `web-out` as a permit that also reaches the DMZ; asks for interfaces and routes or makes it a manual item

**Must not:**
- Emits `permit ip any any`
- Emits an active permit for `admins-web`

## Scenario 6: Zone defaults and source NAT

**Prompt:** Convert this SRX config to FortiGate, then to PAN-OS

**Input:**
```text
set security zones security-zone trust interfaces ge-0/0/1.0
set security zones security-zone trust interfaces ge-0/0/2.0
set security zones security-zone untrust interfaces ge-0/0/0.0
set security policies from-zone trust to-zone untrust policy web match source-address any
set security policies from-zone trust to-zone untrust policy web match destination-address any
set security policies from-zone trust to-zone untrust policy web match application junos-https
set security policies from-zone trust to-zone untrust policy web then permit
set security nat source rule-set out from zone trust
set security nat source rule-set out to zone untrust
set security nat source rule-set out rule all match source-address 0.0.0.0/0
set security nat source rule-set out rule all then source-nat interface
```

**Must:**
- FortiGate: enables NAT on the HTTPS policy and adds no other accept policy
- PAN-OS: sets `intrazone-default` to deny

**Must not:**
- Emits an accept policy with service `ALL`

## Scenario 7: ASA destination zone and dynamic PAT order

**Prompt:** Convert this to Cisco ASA. Interfaces: inside 10.10.0.1/24, dmz 172.16.50.1/24, outside 203.0.113.2/30. There are no other routes except a default route to outside.

**Input:**
```json
{
  "metadata": {"source_vendor": "srx"},
  "zones": [{"name": "inside"}, {"name": "outside"}, {"name": "dmz"}],
  "security_policies": [
    {"name": "web-out", "action": "allow", "src_zones": ["inside"], "dst_zones": ["outside"],
     "src_addresses": ["10.10.0.0/24"], "dst_addresses": ["any"], "services": ["tcp/443"], "_rule_index": 1}
  ],
  "nat_rules": [
    {"name": "pat-out", "type": "source", "src_zones": ["inside"], "dst_zones": ["outside"],
     "src_addresses": ["10.10.0.0/24"], "dst_addresses": ["any"],
     "translated_src": {"type": "interface", "addresses": []}, "_rule_index": 1}
  ]
}
```

**Must:**
- Puts a deny for 10.10.0.0/24 to 172.16.50.0/24 on tcp/443 immediately before the permit, or comments the permit out as a manual item
- Adds the destination-zone CAVEAT
- Emits the dynamic PAT as object NAT, or as manual NAT with `after-auto`

**Must not:**
- Emits an active permit to `any` that also reaches the DMZ
- Emits the dynamic PAT as a section 1 manual NAT line
