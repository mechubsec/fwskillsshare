# IPsec-in-IPsec Config Template

De-identified, annotated template for two SRX4700 peers (`PEER-A`, `PEER-B`)
hosting an inner and an outer tunnel each, paraphrased from the design in the
HPE TechPost article (see `source-index.md`) with neutral names and
documentation addresses. It is a drafting aid: do not push it. Every push needs
explicit approval, `commit confirmed` and the checks in `verification.md`.

Contents:

- [Placeholders](#placeholders)
- [Addressing plan](#addressing-plan)
- [Peer A](#peer-a)
- [Peer B differences](#peer-b-differences)
- [Optional MACsec layer](#optional-macsec-layer)
- [Statements that fail commit check on vSRX](#statements-that-fail-commit-check-on-vsrx)

## Placeholders

| Placeholder | Meaning |
|---|---|
| `<PSK-OUTER>`, `<PSK-INNER>` | IKE pre-shared key per layer, set by the user on each device |
| `<PPK-OUTER-KEY-ID>`, `<PPK-OUTER-KEY>`, `<PPK-INNER-KEY-ID>`, `<PPK-INNER-KEY>` | RFC 8784 static profile values per layer, set by the user |
| `<ENCLAVE-A-SUBNET>`, `<ENCLAVE-B-SUBNET>`, `<ENCLAVE-APPS>` | Enclave prefixes and the applications allowed between them |
| `<CKN>`, `<CAK>` | MACsec connectivity association key name and key |
| `<PORT-PROFILE>` | 400G port profile name valid for the installed release |
| `<TRANSPORT-IF>`, `<ENCLAVE-IF>` | Physical interface names |

## Addressing plan

Two virtual routers per device. All addresses are from documentation ranges
(RFC 5737) and exist only to show the roles.

| Role | Peer A | Peer B |
|---|---|---|
| Enclave LAN (inner-trust) | 198.51.100.1/24 | 198.51.101.1/24 |
| Inner-untrust (inner IKE/ESP source) | 192.0.2.10/26 | 192.0.2.74/26 |
| Outer-trust (next hop of the inner side) | 192.0.2.1/26 | 192.0.2.65/26 |
| Outer-untrust (transport) | 203.0.113.1/24 | 203.0.113.2/24 |
| Inner `st0.1` | 10.255.0.2/31 | 10.255.0.3/31 |
| Outer `st0.0` | 10.255.0.0/31 | 10.255.0.1/31 |

In the lab, one device played all four roles per site; the "inner-untrust" and
"outer-trust" units are two ends of an internal hop, optionally MACsec
protected, carried by the transport device as separate VLANs. Use your own
addressing and record it in your IP plan.

## Peer A

Physical layer and 400G profile (disruptive to the PIC; approval first):

```
set chassis fpc 1 pic 0 port-profile <PORT-PROFILE>
set chassis fpc 1 pic 1 port-profile <PORT-PROFILE>
set interfaces <ENCLAVE-IF> vlan-tagging
set interfaces <ENCLAVE-IF> mtu 9000
set interfaces <ENCLAVE-IF> unit 100 description inner-trust
set interfaces <ENCLAVE-IF> unit 100 vlan-id 100
set interfaces <ENCLAVE-IF> unit 100 family inet address 198.51.100.1/24
set interfaces <ENCLAVE-IF> unit 101 description inner-untrust
set interfaces <ENCLAVE-IF> unit 101 vlan-id 101
set interfaces <ENCLAVE-IF> unit 101 family inet address 192.0.2.10/26
set interfaces <TRANSPORT-IF> vlan-tagging
set interfaces <TRANSPORT-IF> mtu 9000
set interfaces <TRANSPORT-IF> unit 101 description outer-trust
set interfaces <TRANSPORT-IF> unit 101 vlan-id 101
set interfaces <TRANSPORT-IF> unit 101 family inet address 192.0.2.1/26
set interfaces <TRANSPORT-IF> unit 102 description outer-untrust
set interfaces <TRANSPORT-IF> unit 102 vlan-id 102
set interfaces <TRANSPORT-IF> unit 102 family inet address 203.0.113.1/24
set interfaces st0 unit 0 description outer-vpn
set interfaces st0 unit 0 family inet address 10.255.0.0/31
set interfaces st0 unit 1 description inner-vpn
set interfaces st0 unit 1 family inet address 10.255.0.2/31
```

Notes: the large MTU is on the physical interface; the tunnel units inherit
less usable payload because of the encapsulation, so test with the largest
inner packet (see `verification.md`). The addressed `st0` units are for
troubleshooting only.

Virtual routers. The inner router reaches the remote enclave through the inner
tunnel and the remote inner-untrust address through the outer-trust next hop;
the outer router reaches that same remote inner-untrust address through the
outer tunnel:

```
set routing-instances vr-inner instance-type virtual-router
set routing-instances vr-inner interface <ENCLAVE-IF>.100
set routing-instances vr-inner interface <ENCLAVE-IF>.101
set routing-instances vr-inner interface st0.1
set routing-instances vr-inner routing-options static route 198.51.101.0/24 next-hop st0.1
set routing-instances vr-inner routing-options static route 192.0.2.64/26 next-hop 192.0.2.1
set routing-instances vr-outer instance-type virtual-router
set routing-instances vr-outer interface <TRANSPORT-IF>.101
set routing-instances vr-outer interface <TRANSPORT-IF>.102
set routing-instances vr-outer interface st0.0
set routing-instances vr-outer routing-options static route 192.0.2.64/26 next-hop st0.0
```

Zones (six; each `st0` unit in its own zone; IKE and ping only where the IKE
gateway terminates):

```
set security zones security-zone inner-trust interfaces <ENCLAVE-IF>.100 host-inbound-traffic system-services ping
set security zones security-zone inner-untrust interfaces <ENCLAVE-IF>.101 host-inbound-traffic system-services ping
set security zones security-zone inner-untrust interfaces <ENCLAVE-IF>.101 host-inbound-traffic system-services ike
set security zones security-zone outer-trust interfaces <TRANSPORT-IF>.101 host-inbound-traffic system-services ping
set security zones security-zone outer-untrust interfaces <TRANSPORT-IF>.102 host-inbound-traffic system-services ping
set security zones security-zone outer-untrust interfaces <TRANSPORT-IF>.102 host-inbound-traffic system-services ike
set security zones security-zone inner-vpn interfaces st0.1 host-inbound-traffic system-services ping
set security zones security-zone outer-vpn interfaces st0.0 host-inbound-traffic system-services ping
```

IKE. Each layer has its **own** IKE policy and pre-shared key, so one leaked key does
not open both. Both use the same proposal: GCM is required for offload, group
20 for the exchange. Each gateway names the interface that sends its IKE (a unit
in a virtual router) and the local address on it:

```
set security ike proposal ike-gcm authentication-method pre-shared-keys
set security ike proposal ike-gcm dh-group group20
set security ike proposal ike-gcm encryption-algorithm aes-256-gcm
set security ike proposal ike-gcm lifetime-seconds 28800
set security ike policy ike-pol-outer proposals ike-gcm
set security ike policy ike-pol-outer pre-shared-key ascii-text "<PSK-OUTER>"
set security ike policy ike-pol-inner proposals ike-gcm
set security ike policy ike-pol-inner pre-shared-key ascii-text "<PSK-INNER>"
set security ike gateway gw-outer ike-policy ike-pol-outer
set security ike gateway gw-outer address 203.0.113.2
set security ike gateway gw-outer local-address 203.0.113.1
set security ike gateway gw-outer external-interface <TRANSPORT-IF>.102
set security ike gateway gw-outer version v2-only
set security ike gateway gw-outer dead-peer-detection
set security ike gateway gw-inner ike-policy ike-pol-inner
set security ike gateway gw-inner address 192.0.2.74
set security ike gateway gw-inner local-address 192.0.2.10
set security ike gateway gw-inner external-interface <ENCLAVE-IF>.101
set security ike gateway gw-inner version v2-only
set security ike gateway gw-inner dead-peer-detection
```

Optional PPK (RFC 8784), **[unverified on vSRX]**. One profile per layer, with different
keys; each layer's profile has the same contents on both peers:

```
set security key-manager profiles ppk-outer static key-id ascii-text "<PPK-OUTER-KEY-ID>"
set security key-manager profiles ppk-outer static key ascii-text "<PPK-OUTER-KEY>"
set security key-manager profiles ppk-inner static key-id ascii-text "<PPK-INNER-KEY-ID>"
set security key-manager profiles ppk-inner static key ascii-text "<PPK-INNER-KEY>"
set security ike gateway gw-outer ppk-profile ppk-outer
set security ike gateway gw-inner ppk-profile ppk-inner
```

IPsec. `extended-sequence-number` and `anti-replay-window-size 4096` are the
high-rate settings (rejected by vSRX, see the last section).
`establish-tunnels immediately` appears on Peer A only:

```
set security ipsec proposal ipsec-gcm encryption-algorithm aes-256-gcm
set security ipsec proposal ipsec-gcm lifetime-seconds 3600
set security ipsec proposal ipsec-gcm extended-sequence-number
set security ipsec policy ipsec-pol perfect-forward-secrecy keys group20
set security ipsec policy ipsec-pol proposals ipsec-gcm
set security ipsec vpn vpn-outer bind-interface st0.0
set security ipsec vpn vpn-outer ike gateway gw-outer
set security ipsec vpn vpn-outer ike ipsec-policy ipsec-pol
set security ipsec vpn vpn-outer ike anti-replay-window-size 4096
set security ipsec vpn vpn-outer establish-tunnels immediately
set security ipsec vpn vpn-inner bind-interface st0.1
set security ipsec vpn vpn-inner ike gateway gw-inner
set security ipsec vpn vpn-inner ike ipsec-policy ipsec-pol
set security ipsec vpn vpn-inner ike anti-replay-window-size 4096
set security ipsec vpn vpn-inner establish-tunnels immediately
```

Policies. The inner side passes only the enclave subnets and applications you name
(replace the placeholders; see `srx-policy`), and logs. The outer side carries only
IKE, ping and ESP between the two inner-untrust /32 addresses, then a global
final deny closes everything else:

```
set applications application ESP protocol 50
set security address-book global address enclave-a <ENCLAVE-A-SUBNET>
set security address-book global address enclave-b <ENCLAVE-B-SUBNET>
set security address-book global address peer-a-inner-untrust 192.0.2.10/32
set security address-book global address peer-b-inner-untrust 192.0.2.74/32
set security policies from-zone inner-trust to-zone inner-vpn policy enclave-out match source-address enclave-a
set security policies from-zone inner-trust to-zone inner-vpn policy enclave-out match destination-address enclave-b
set security policies from-zone inner-trust to-zone inner-vpn policy enclave-out match application <ENCLAVE-APPS>
set security policies from-zone inner-trust to-zone inner-vpn policy enclave-out then permit
set security policies from-zone inner-trust to-zone inner-vpn policy enclave-out then log session-close
set security policies from-zone inner-vpn to-zone inner-trust policy enclave-in match source-address enclave-b
set security policies from-zone inner-vpn to-zone inner-trust policy enclave-in match destination-address enclave-a
set security policies from-zone inner-vpn to-zone inner-trust policy enclave-in match application <ENCLAVE-APPS>
set security policies from-zone inner-vpn to-zone inner-trust policy enclave-in then permit
set security policies from-zone inner-vpn to-zone inner-trust policy enclave-in then log session-close
set security policies from-zone outer-trust to-zone outer-vpn policy inner-peer-out match source-address peer-a-inner-untrust
set security policies from-zone outer-trust to-zone outer-vpn policy inner-peer-out match destination-address peer-b-inner-untrust
set security policies from-zone outer-trust to-zone outer-vpn policy inner-peer-out match application [ junos-ike junos-icmp-ping ESP ]
set security policies from-zone outer-trust to-zone outer-vpn policy inner-peer-out then permit
set security policies from-zone outer-vpn to-zone outer-trust policy inner-peer-in match source-address peer-b-inner-untrust
set security policies from-zone outer-vpn to-zone outer-trust policy inner-peer-in match destination-address peer-a-inner-untrust
set security policies from-zone outer-vpn to-zone outer-trust policy inner-peer-in match application [ junos-ike junos-icmp-ping ESP ]
set security policies from-zone outer-vpn to-zone outer-trust policy inner-peer-in then permit
set security policies global policy final-deny match source-address any
set security policies global policy final-deny match destination-address any
set security policies global policy final-deny match application any
set security policies global policy final-deny then deny
set security policies global policy final-deny then log session-init
```

Lab hardening choices from the source (review against your own policy):

```
set security alg dns disable
set security alg ftp disable
set security alg msrpc disable
set security alg sunrpc disable
set security alg talk disable
set security alg tftp disable
set security alg pptp disable
set security flow drop-flow max-sessions 0
set security flow tcp-session strict-syn-check
```

## Peer B differences

Mirror the addressing plan. Specifically:

- Swap the local and remote addresses in both IKE gateways and name each
  gateway after the peer it points at; the `external-interface` and
  `local-address` use Peer B's own units.
- Swap source and destination in the two outer and the two enclave policies.
- Use the same `<PSK-OUTER>` and `<PSK-INNER>` (and PPKs) as Peer A, layer for layer.
- Use Peer B's VLAN units and addresses in the interfaces, virtual routers and
  zones, with the remote prefixes reversed in the static routes.
- **Omit `establish-tunnels immediately`** from both VPNs. One initiator per
  tunnel is enough.
- If MACsec is used, reverse the key-server priority on the outer-untrust link.

## Optional MACsec layer

The lab protected the inner-untrust to outer-trust hop and the outer-untrust
link with MACsec. In production, associate MACsec only with links to the next
hop device. Two associations per link, each with its own `<CKN>`/`<CAK>`:

```
set security macsec connectivity-association ca-transport cipher-suite gcm-aes-xpn-256
set security macsec connectivity-association ca-transport security-mode static-cak
set security macsec connectivity-association ca-transport mka sak-rekey-interval 3600
set security macsec connectivity-association ca-transport mka key-server-priority 255
set security macsec connectivity-association ca-transport mka eapol-address lldp-multicast
set security macsec connectivity-association ca-transport pre-shared-key ckn <CKN>
set security macsec connectivity-association ca-transport pre-shared-key cak "<CAK>"
set security macsec interfaces <TRANSPORT-IF> unit 102 connectivity-association ca-transport
```

On the other end of the link use the same CKN and CAK and
`key-server-priority 1`. XPN needs the rekey interval; the `eapol-address`
line is only for transport devices that would otherwise consume MKA. The
`unit` binding needs Junos 26.2 on the SRX4700.

## Statements that fail commit check on vSRX

These were rejected on vSRX 26.2R1.7 (2026-12-18) and are expected on the
SRX4700 only:

- `set security ipsec proposal ipsec-gcm extended-sequence-number`
- `set security ipsec vpn <vpn> ike anti-replay-window-size 4096`
- `set security macsec interfaces <if> unit <unit> connectivity-association <ca>`
- `set security macsec connectivity-association <ca> cipher-suite gcm-aes-xpn-256`

To commit-check this template on a vSRX, drop those four statements, map the
interfaces to vSRX names, and bind MACsec to the whole interface. PPK was not
checkable. See `vsrx-commit-check-2026-12-18.md`.
