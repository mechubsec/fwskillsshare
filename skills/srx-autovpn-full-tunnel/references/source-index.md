# SRX AutoVPN Full-Tunnel Backhaul — Source Index

Retrieved: 2026-06-29

- [SRX AutoVPN — Full-Tunnel Backhaul (lab)](source-design-summary.md)
  - URL: https://github.com/anderson-jason573/srx-autovpn-backhaul-public
  - Author: Jason Anderson
  - Topic: Validated four-vSRX (Junos 23.2R2.21) + Cisco IOS-XE lab. AutoVPN
    dynamic `group-ike-id` hub, traffic selectors + Auto Route Insertion (ARI),
    single shared `st0.0`, full-tunnel backhaul, hub source-NAT internet egress,
    spoke-to-spoke hairpin, anti-recursion route, and the vSRX management-default
    ECMP caveat. `source-design-summary.md` is a derived summary of this lab.

- [AutoVPN on Hub-and-Spoke Devices | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/topics/topic-map/security-autovpn-on-hub-and-spoke-devices.html)
  - Source: Juniper Junos IPsec VPN documentation
  - Topic: AutoVPN dynamic gateway, `group-ike-id`, and hub/spoke roles.

- [Understanding Traffic Selectors in Route-Based VPNs | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/topics/topic-map/security-traffic-selectors-in-route-based-vpns.html)
  - Source: Juniper Junos IPsec VPN documentation
  - Topic: Traffic selectors, `local-ip`/`remote-ip` narrowing, and ARI.

- [Example: Configuring AutoVPN with Pre-Shared Key | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/interfaces-next-gen-services/topics/example/configuring-auto-vpn-pre-shared-key.html)
  - Source: Juniper Junos documentation
  - Topic: Worked AutoVPN PSK example (hub dynamic gateway + spoke identities).

- [IPsec VPN User Guide | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/index.html)
  - Source: Juniper Junos IPsec VPN documentation
  - Topic: IKE/IPsec proposals, policies, gateways, `st0` bind-interface, and
    operational `show`/`clear` commands.

- [SRX AutoVPN / PSK with Linux strongSwan](https://techpost.hpe.com/articles/srx-autovpn-psk-with-linux-strongswan/article/)
  - Author: Karel Hendrych, HPE TechPost, 2024-07-30
  - Topic: Seeded-PSK `group-ike-id` hub with strongSwan spokes (IKED, traffic-selector
    narrowing, ARI) and Junos 23.4 IKE peer blocklists. Basis for
    `ike-peer-blocklists.md` and `strongswan-spoke.md`.

## Inspiration and license boundary

v1.1 additionally incorporates a community field report (upstream fwskillsshare issues #5/#6,
https://github.com/mechubsec/fwskillsshare/issues/5): 24.4R1/25.4R1 commit
constraints (ike-user-type + IKEv2 + PSK; traffic-selector 0.0.0.0/0 with a static
gateway address) and NAT-T findings (double-NAT, host-inbound ike).
The ike-user-type + IKEv2 + PSK rejection is lab-observed and not in Juniper documentation:
Juniper's IPsec VPN Configuration Overview still documents `ike-user-type group-ike-id` /
`shared-ike-id` for AutoVPN without it
(https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/topics/topic-map/security-ipsec-vpn-configuration-overview.html,
HTTP 200, checked 2026-10-09).

The public lab carries no explicit license file. It inspired the topology and
test questions, but the repository is not bundled or relicensed here. The skill
and `source-design-summary.md` are independently written; consult the upstream
repository under its own terms for the original lab.

## Frontmatter sources

- [SRX AutoVPN — Full-Tunnel Backhaul (lab)](https://github.com/anderson-jason573/srx-autovpn-backhaul-public) — Jason Anderson, retrieved 2026-06-29
- [AutoVPN on Hub-and-Spoke Devices | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/topics/topic-map/security-autovpn-on-hub-and-spoke-devices.html) — Juniper Networks, retrieved 2026-06-29
- [Understanding Traffic Selectors in Route-Based VPNs | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/topics/topic-map/security-traffic-selectors-in-route-based-vpns.html) — Juniper Networks, retrieved 2026-06-29
- [Example: Configuring AutoVPN with Pre-Shared Key | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/interfaces-next-gen-services/topics/example/configuring-auto-vpn-pre-shared-key.html) — Juniper Networks, retrieved 2026-06-29
- [IPsec VPN User Guide | Junos OS](https://www.juniper.net/documentation/us/en/software/junos/vpn-ipsec/index.html) — Juniper Networks, retrieved 2026-06-29
- [Field report: 12-branch vSRX3 lab, Junos 24.4R1.9 / 25.4R1.12 (commit blockers + NAT-T findings)](https://github.com/mechubsec/fwskillsshare/issues/5) — community field report (upstream fwskillsshare issues #5, #6), retrieved 2026-07-02
- [SRX AutoVPN / PSK with Linux strongSwan](https://techpost.hpe.com/articles/srx-autovpn-psk-with-linux-strongswan/article/) — Karel Hendrych, HPE TechPost, 2024-07-30, retrieved 2026-12-18
