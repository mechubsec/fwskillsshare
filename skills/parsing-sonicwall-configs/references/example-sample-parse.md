# Worked Example: CLI Text

## Contents

- [Input](#input)
- [Parse](#parse)
- [What not to conclude](#what-not-to-conclude)

Synthetic. Built from the command grammar in `config-format.md`; it is not a
capture from a device.

## Input

```
address-object ipv4 "Mail Server" host 192.0.2.25 zone DMZ
address-group ipv4 "Outer"
    address-object ipv4 "Mail Server"
    address-group ipv4 "Inner"
    exit
service-object "Mail Alt" TCP 2525 2525
access-rule ipv4 from WAN to DMZ action discard source address name "All WAN IP" port any service name "Mail Alt" destination address group "Outer"
    priority manual 3
    logging
    users excluded group "Contractors"
    exit
nat-policy ipv4 inbound X1 outbound any source any translated-source original destination name "Mail Public" translated-destination name "Mail Server" service name SMTP translated-service name "Mail Alt"
```

## Parse

- `Outer` is one group with members `Mail Server` and `Inner`: the indented
  `address-group` line is a member, not a new group. `Inner` is referenced but
  never defined, so warn.
- Policy `WAN-DMZ-3`: `src_addresses: ["All WAN IP"]` (defined as a `dynamic`
  object, `kind: "unresolved"`), `dst_addresses: ["Outer"]`,
  `services: ["Mail Alt"]`, `action: "drop"`, `log_end: true`,
  `unexpressed_conditions: ["users-excluded: Contractors"]`. It blocks less than
  its other fields show. Priority 3 is not proof of its position: lower-first is
  unverified, so check the device's WAN to DMZ table.
- NAT: `type: "destination"`, `dst_addresses: ["Mail Public"]`,
  `services: ["SMTP"]`, `translated_dst: "Mail Server"`,
  `translated_port: "Mail Alt"`, `disabled: false`. No interfaces were
  supplied: `src_zones: ["any"]`, `dst_zones: ["any"]`,
  `unexpressed_conditions: ["inbound-interface: X1"]`. `Mail Public` and `SMTP`
  are not defined here: warn, do not assume an address or port 25.

## What not to conclude

No zones or interfaces were supplied, so zone types, default rules and built-in
addresses are unknown. The input is partial: say that nothing can be concluded
about traffic not covered by these lines.
