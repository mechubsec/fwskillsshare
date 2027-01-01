# Third-Party Spoke: strongSwan (Linux) into an SRX AutoVPN Hub with PSK

Pattern from Karel Hendrych, "SRX AutoVPN / PSK with Linux strongSwan", HPE
TechPost, 2024-07-30 (see `source-index.md`): Debian 12 strongSwan spokes and a
vSRX 23.4 hub. strongSwan snippets below are **illustrative text with
placeholders**, not a deployable package.

## Prerequisites on the hub

- **IKED must be the IKE daemon.** The article states vSRX 23.4 ships the older
  KMD daemon by default and needs the `junos-ike` package
  (`request system software add optional://junos-ike.tgz`). SRX1600/2300/4300
  and SPC3 platforms already run IKED; branch SRX does not support IKED.
  Multiple remote traffic-selector prefixes in one CHILD SA need Junos 21.1+ on
  IKED platforms.
- Junos 23.4+ if you want peer blocklists (`ike-peer-blocklists.md`).

## Hub gateway (article, seeded PSK, group IKE ID)

```
set security ike policy ike-pol-1 seeded-pre-shared-key ascii-text "<SEED-PLACEHOLDER>"
set security ike gateway gw-01 ike-policy ike-pol-1
set security ike gateway gw-01 dynamic hostname .autovpn-01.example
set security ike gateway gw-01 dynamic ike-user-type group-ike-id
set security ike gateway gw-01 local-identity hostname gw-01.autovpn-01.example
set security ike gateway gw-01 external-interface ge-0/0/0.0
set security ike gateway gw-01 local-address <HUB_WAN>
set security ike gateway gw-01 version v2-only
set security ipsec vpn vpn-1 bind-interface st0.0
set security ipsec vpn vpn-1 ike gateway gw-01
set security ipsec vpn vpn-1 ike ipsec-policy ipsec-pol-1
set security ipsec vpn vpn-1 traffic-selector ts-1 local-ip 0.0.0.0/0
# the spoke supernet; 0.0.0.0/0 would let any spoke propose any prefix (route hijack, see SKILL.md)
set security ipsec vpn vpn-1 traffic-selector ts-1 remote-ip 192.168.0.0/16
```

## IKE-ID and group-IKE-ID expectations

- `dynamic hostname .autovpn-01.example` is the **common suffix**; the spoke's
  IKE ID must be a hostname ID ending in it (`spoke-01.autovpn-01.example`).
- The spoke sets `local id` to that FQDN and `remote id` to the hub's
  `local-identity` (`gw-01.autovpn-01.example`). A mismatch on either side fails
  IKE_AUTH.
- **Seeded PSK:** the hub derives a per-IKE-ID key from the seed. Read it on the
  hub per spoke with `show security ike pre-shared-key gateway-name gw-01
  user-id spoke-01.autovpn-01.example`, and give it to that spoke only (out of
  band, never in the repo). The user runs this at the console, never the agent or
  an MCP tool, and does not paste the output: it prints a live key. The `secrets` entry on the spoke is keyed to the
  hub's ID.
- Use a unique IKE ID per device; blocklists and seeded keys both operate per
  IKE ID.

## strongSwan side (illustrative `swanctl.conf`, placeholders)

```
connections {
  srx {
    remote_addrs = <HUB_WAN>
    version = 2
    proposals = aes256gcm16-prfsha384-ecp384
    keyingtries = 0                 # retry indefinitely
    dpd_delay = 30
    rekey_time = 8h
    mobike = no                     # otherwise ESP is UDP-encapsulated even without NAT
    local  { auth = psk  id = spoke-01.autovpn-01.example }
    remote { auth = psk  id = gw-01.autovpn-01.example }
    children {
      srx {
        local_ts  = <SPOKE_LOCAL_TS>
        remote_ts = <HUB_PREFIX_1>, <HUB_PREFIX_2>   # two TS in one CHILD SA
        esp_proposals = aes256gcm16-ecp384
        start_action = start
        close_action = start
        dpd_action = start
      }
    }
  }
}
secrets {
  ike-srx { id = gw-01.autovpn-01.example  secret = <SEEDED-PSK-FROM-HUB> }
}
```

Match the proposals to the hub's IKE and IPsec proposals (the article used
group 20, AES-256-GCM on both sides). NAT-T still engages automatically when a
NAT is in the path.

## Traffic selector and route-based interplay

- The Linux side here is policy-based: it proposes its own `local_ts` and
  `remote_ts`. The hub's configured `local-ip 0.0.0.0/0` / `remote-ip 192.168.0.0/16` selector is
  **narrowed** to what the spoke proposes; `show security ipsec traffic-selector
  interface-name st0.0` shows the narrowed result per IKE ID.
- The hub inserts ARI (`ARI-TS`) routes via `st0.0` for the spoke's `local_ts`
  prefixes, so the hub needs no static routes to spokes. Metric and preference
  are settable per traffic selector.
- A route-based Linux spoke (VTI/XFRM interface) would propose `0.0.0.0/0` for
  both sides. The article avoids that with a dummy interface: the spoke's
  tunnelled source is a `/32` on `dummy0`, and `ip route ... src <dummy-ip>`
  steers hub prefixes into the policy match. For full tunnel, the narrowed
  selector must instead cover what the spoke should backhaul; the 0/0
  wildcard-with-static-gateway commit rule in SKILL.md applies to **SRX** spokes
  and not to this dynamic hub gateway.
- Keep Linux firewalling in place (nftables) so remote prefixes are never
  forwarded unencrypted.
- Anti-recursion still applies on the spoke: keep a host route for the hub WAN
  address via the underlay next hop.

## Seeded PSK versus PKI

| | Seeded PSK | PKI |
|---|---|---|
| Setup effort | Low: one seed on hub, one derived key per spoke | CA, enrollment, renewal |
| Zero-touch per spoke | Yes (shared suffix) | Yes |
| Revoke one device | Blocklist its IKE ID (23.4+); ID cannot be reused until all PSKs refresh | Revoke certificate; the IKE ID can be reused |
| Key material at risk | Per-spoke PSK stored on third-party host | Private key on third-party host |
| Fits | Small estates, third-party peers | Large estates |

The article argues blocklists make seeded PSK reasonable for third-party spokes
where protection of PKI material is uncertain, and that PKI remains easier to
recover from. Its Appendix 1 covers the PKI variant for both sides.

## Conflict with the SKILL.md version constraint

SKILL.md records that `dynamic ike-user-type` + IKEv2 + `pre-shared-key` is
rejected on 24.4R1+/25.4R1. The article uses **`seeded-pre-shared-key`** with
`group-ike-id` on Junos 23.4 and does not hit it. Whether the seeded form
commits on 24.4R1+ is [unverified]: see the lab check.

## Lab check

commit-checked on vSRX 26.2R1.7, 2026-12-18 (device `lab-vsrx-1`, commit
check only, nothing committed, placeholder secrets):

| Item | Result |
|---|---|
| `dynamic hostname .autovpn-01.example` + `dynamic ike-user-type group-ike-id` | Parses (only the missing `ike-policy` was flagged when checked alone). |
| Gateway, IPsec policy/VPN, `traffic-selector ts-1` 0/0 + 0/0, `st0.0` bind, with plain `pre-shared-key ascii-text` | Parses; commit check fails with "When dynamic ike-user-type is configured, IKEv2 with authentication-method pre-shared-key is not allowed". Reproduces the SKILL.md constraint on 26.2R1.7. |
| `security ike policy ike-pol-1 seeded-pre-shared-key ascii-text "<placeholder>"` | NETCONF "syntax error" on this vSRX, so the seeded-PSK hub could not be commit-checked. Cause not established; the article requires IKED (`junos-ike`), which this vSRX may lack [unverified]. |
| `local-identity hostname gw-01.autovpn-01.example` | Refused by the MCP: "not in the junos-es 26.2 API catalog" (nearest `local-identity hostname identity-hostname`). Not worked around. [unverified on vSRX] |
| `show security ike pre-shared-key ...`, ARI and traffic-selector `show` output, strongSwan config | [unverified]; from the article only. |
