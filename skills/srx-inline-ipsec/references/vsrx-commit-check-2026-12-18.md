# vSRX commit-check results, 2026-12-18

First-party evidence for `srx-inline-ipsec`. These are commit-check results on
**vSRX 26.2R1.7** (a lab device) taken on 2026-12-18. The IPsec-in-IPsec design
from the source article was loaded as a candidate, commit-checked and
discarded through the Junos MCP `commit_check_config` tool. **Nothing was
committed.** The article configuration (SRX4700 Junos 26.2R1-S2.3) was mapped
to vSRX interface names (two of the 400G interfaces to `ge-0/0/3` and
`ge-0/0/4`) and used dummy keys.

This is syntax evidence only. No SRX4700 was available, so inline offload,
licensing, slice distribution, ESP service offload and throughput are not
covered.

## Valid on vSRX 26.2R1.7

- The full nested design: `vr-inner` and `vr-outer` virtual routers, `st0.0`
  and `st0.1`, two IKEv2 gateways each with an `external-interface` on a unit
  inside a virtual router and a `local-address`, and the six zones
  (outer-untrust, outer-trust, inner-trust, inner-untrust, outer-vpn,
  inner-vpn).
- IKE proposal `dh-group group20` with `aes-256-gcm`; IPsec proposal
  `aes-256-gcm` with lifetime 3600; `perfect-forward-secrecy keys group20`;
  `establish-tunnels immediately`; `dead-peer-detection`.
- `set applications application ESP protocol 50` and an outer policy matching
  `application [ junos-ike junos-icmp-ping ESP ]` between the inner peers' /32
  addresses.
- `set security flow drop-flow max-sessions 0` and
  `set security flow tcp-session strict-syn-check`.
- MACsec connectivity association with `security-mode static-cak`,
  `mka sak-rekey-interval 3600`, `mka key-server-priority 255`,
  `mka eapol-address lldp-multicast` and a pre-shared CKN and CAK, bound per
  physical interface:
  `set security macsec interfaces ge-0/0/4 connectivity-association <ca>`.

## Rejected on vSRX 26.2R1.7

Statements the article uses on the SRX4700 (26.2R1-S2.3):

| Statement | Result |
|---|---|
| `set security ipsec proposal <p> extended-sequence-number` | "syntax error" |
| `set security ipsec vpn <v> ike anti-replay-window-size 4096` | "syntax error" |
| `set security macsec interfaces ge-0/0/4 unit 1062 connectivity-association <ca>` (per-IFL binding) | "syntax error, expecting <identifier>" |
| `set security macsec connectivity-association <ca> cipher-suite gcm-aes-xpn-256` | "Invalid numeric value: 'gcm-aes-xpn-256'" |

Interpretation: not established. The lab vSRX lists no IKE package in
`show version` and has no `show security ike peers blocked` command, so it
appears to run without `junos-ike` (iked). The IPsec rejections (ESN, the 4096
window) may come from that rather than from the platform. The MACsec ones
(per-unit binding, XPN cipher) are more likely platform limits. Do not port them to vSRX or other SRX
models without a commit check on the target platform. A failure on vSRX says
nothing about whether the SRX4700 accepts them.

## Not tested

- **PPK** (`security key-manager profiles <p> static key-id|key ascii-text` and
  `security ike gateway <g> ppk-profile <p>`). Both Junos MCP servers in the
  lab refused `security key-manager` before contacting the device ("not in the
  junos-es 26.2 API catalog"), in set and text formats. vSRX 26.2R1.7 does
  have `show|clear|request security key-manager` operational commands. PPK is
  therefore marked **[unverified on vSRX]**.
- Inline IPsec offload, the licence, slice distribution, ESP service offload
  and throughput: these need SRX4700 hardware.
