# vSRX commit-check results, 2026-12-18

First-party evidence for `srx-remote-access-ikev2`. These are commit-check
results on **vSRX 26.2R1.7** (a disposable lab device) taken on 2026-12-18.
Representative statements from the two source articles were loaded as
candidates, commit-checked and discarded through the Junos MCP
`commit_check_config` tool, in small blocks to isolate rejections. **Nothing
was committed.** Addresses are documentation ranges and secrets are
placeholders.

This is syntax evidence only. No client (Android, iOS, Windows, JSC), RADIUS
server, JIMS server, certificate authority or EVPN/VXLAN fabric was involved,
so interoperability, authorization, address assignment, certificates and
traffic are not covered. Statements the source ran on Junos 24.4 or 25.4 are
checked here against 26.2R1.7, a different release.

## Caveat that applies to every rejection below

The lab vSRX lists no IKE package in `show version`, so it appears to run
without `junos-ike` (iked). Several rejections below may come from that rather
than from the release or the syntax. Do not conclude a statement is wrong from
a rejection here. Where the MCP refused a path as "not in the API catalog" the
statement was not sent to the device at all; those are marked
**[unverified on vSRX]**.

## Valid on vSRX 26.2R1.7

- Access profile with `authentication-order radius`, `address-assignment pool`
  and `inet6-pool`, a RADIUS server, and `access address-assignment` pools for
  inet and inet6 with `range`, `xauth-attributes primary-dns` and
  `primary-dns-ipv6`.
- IKE proposal `pre-shared-keys` with `dh-group group16`, `aes-256-gcm` and
  `lifetime-seconds 57600`; IKE policy `proposals`; IPsec proposal and policy
  with `protocol esp`, `aes-256-gcm`, `lifetime-seconds 3900`; `st0` unit with
  `family inet` and `inet6` in a zone.
- Certificate path: IKE proposal `rsa-signatures` with `dh-group group20`;
  IKE policy `certificate local-certificate <id>` (the named certificate need
  not exist for the check to pass); dynamic gateway with `user-at-hostname`,
  `ike-user-type shared-ike-id`, `dead-peer-detection probe-idle-tunnel`,
  `aaa access-profile`, `aaa use-routing-instance-address`, `version v2-only`,
  `fragmentation size 1200`; IPsec policy `perfect-forward-secrecy keys
  group20`; IPsec VPN with `bind-interface st0.101`, a traffic selector with
  `local-ip` and `remote-ip`; a `virtual-router` instance with the `st0` unit
  and `access address-assignment pool` with `family inet network` and `range`.
- PSK gateway statements (group-ike-id design) parse when sent together:
  `dynamic user-at-hostname`, `dynamic ike-user-type group-ike-id`,
  `external-interface`, `local-address`, `version v2-only`, `fragmentation
  size 1280` and `aaa access-profile <p> config-payload-password`.
- `security remote-access client-config` statements `connection-mode always`,
  `no-eap-tls`, `credentials password`, `dead-peer-detection interval` and
  `threshold`, `domain-name`; `security remote-access profile` with
  `ipsec-vpn`, `access-profile`, `client-config`.
- `services user-identification identity-management connection` with
  `connect-method https`, `port 8443`, `primary address`, `client-id`,
  `client-secret`, and `batch-query query-interval`.
- `security tcp-encap profile <p> log`; zone host-inbound services `https`,
  `tcp-encap` and `ike`; a policy `match source-identity "<domain>\\<group>"`
  (the backslash is doubled in set format).
- `set security zones security-zone <z> vrf <instance>` against a
  `virtual-router` instance.

## Rejected or blocked on vSRX 26.2R1.7

| Statement or block | Result |
|---|---|
| `set security ike policy <p> seeded-pre-shared-key ascii-text "<seed>"` | "syntax error" |
| IKE gateway with `dynamic ike-user-type group-ike-id` plus a plain `pre-shared-key` policy | commit-check error: with a dynamic ike-user-type, IKEv2 pre-shared-key authentication is refused (message truncated by the MCP redaction) |
| `set security remote-access profile <p> options user-domain <domain>` | "syntax error" |
| `security remote-access` profile and client-config statements on their own | commit-check errors only for missing dependencies: web-management must be enabled, the referenced IPsec VPN and access profile must exist |

Interpretation: not established. The combination of the group-ike-id PSK
error and the seeded-PSK syntax error points at the missing `junos-ike`
package, consistent with the sources' statement that this design needs IKED
(the Android article's group-ike-id PSK design uses the seeded key). The
`options user-domain` rejection is the JSC and JIMS link the source ties to
Junos 24.4; it may need IKED, may need JIMS-related configuration, or may
differ on 26.2. It is not proven wrong. Dependency errors for the other
`security remote-access` statements show those paths exist.

## Refused by the MCP before reaching the device ([unverified on vSRX])

| Statement | MCP response |
|---|---|
| `set security ike gateway <gw> local-identity hostname <fqdn>` | "not in the junos-es 26.2 API catalog" (nearest suggestions listed `local-identity hostname identity-hostname`) |
| `set routing-instances <vrf> route-distinguisher <ip:id>` and `vrf-target target:<as>:<n>` literals | "not in the junos-es 26.2 API catalog" |
| The first all-in-one PSK candidate | refused for the same `local-identity hostname` path; the redaction hid the path name, so the block was re-run in smaller pieces |

The MCP refused these before contacting the device, so no result is recorded
for them and no workaround was attempted.

## Not tested

- Client interoperability (Android, iOS, Windows, JSC), including the
  EAP-MSCHAPv2 padding issue and the iOS first-rekey disconnect.
- RADIUS authorization from the IKE-ID, JIMS push and polling, AD and NPS.
- Certificate enrollment, ACME, revocation behaviour, CA chain delivery.
- EVPN/VXLAN type-5, ARI-TS export (`from protocol ari-ts`) and actual
  VRF-to-zone traffic handling on 25.4 hardware.
- The `junos-ike` package install itself (a software change; not attempted).
