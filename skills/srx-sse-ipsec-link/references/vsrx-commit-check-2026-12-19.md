# vSRX commit-check results, 2026-12-19

First-party evidence for `srx-sse-ipsec-link`. Commit-check results on **vSRX
26.2R1.7** (disposable lab device `bench-vsrx-inet`) taken on 2026-12-19 through
the Junos MCP `commit_check_config` tool, which loads a candidate, runs
commit-check and discards it. **Nothing was committed.** Addresses are
documentation ranges, secrets are placeholders, and statements were sent in
small blocks to isolate rejections.

Syntax evidence only. No SSE tenant, POP, IKE negotiation, DPD, VPN monitor
probe, failover or fail-open traffic was exercised, so none of the article's
timings or logs are reproduced.

## Caveat that applies to every rejection below

The lab vSRX lists no IKE package in `show version`, so it appears to run
without `junos-ike` (iked). Rejections below may come from that rather than the
release or the syntax. Where the MCP refused a path as "not in the API
catalog", the statement never reached the device; it is marked
**[unverified on vSRX]** and was not worked around.

## Valid

- IKE gateway with two addresses, `dead-peer-detection interval 5` and
  `threshold 5`, `external-interface`, `local-address`, `version v2-only`.
- IKE gateway with **five** addresses plus DPD.
- `security ipsec vpn-monitor-options interval 5 threshold 6`; IPsec
  proposal (`aes-256-gcm`, `lifetime-seconds 3600`) and policy with
  `perfect-forward-secrecy keys group20`; VPN with `bind-interface st0.0`,
  `vpn-monitor source-interface`, `destination-ip`, `verify-path
  destination-ip` (documentation IPs), `ike gateway`, `ike ipsec-policy`,
  `establish-tunnels immediately`; `st0` unit with `family inet`.
- Routing instances `vr` and `vr-sse` (virtual-router), static
  `qualified-next-hop st0.0 preference 5` and `st0.1 preference 10`,
  `instance-import <policy>`, `interface st0.n`; a policy-statement with
  `from instance vr`, `then accept` and a rejecting last term.
- Application `ICMP-echo-reply` (`protocol icmp`, `icmp-type echo-reply`);
  policy `from-zone sse to-zone trust` matching it; `security flow tcp-mss
  ipsec-vpn mss 1350`; `security flow power-mode-disable`.
- Junos groups: a group holding an IKE gateway applied with `apply-groups`; a
  group holding a stateless `firewall family inet filter` with `from address`,
  `then discard`/`accept` and `family inet filter input` on an interface.

## Rejected by the device

| Candidate | Message (trimmed) | Reading |
|---|---|---|
| Gateway with 5 addresses and no DPD | `Gateway count should not be more than 1 if DPD is not enabled` | More than one peer needs DPD |
| Gateway with 6 addresses and DPD | `Only maximum of 5 gateways are supported` | Matches the article's 5-peer limit |
| Gateway `address` set to an FQDN that does not resolve (`.example.com`) | `could not resolve name` | Name resolved at commit-check time, consistent with the article's "configuration time" statement; a resolvable name was not tested |
| Group with a gateway lacking `ike-policy` | `Missing mandatory statement: 'ike-policy'` | Test-input mistake, re-run valid |

## [unverified on vSRX]: MCP API catalog refusals

- `ike gateway <name> local-identity user-at-hostname "<id>"` and
  `remote-identity hostname <fqdn>`.
- `policy-options policy-statement <p> term 1 from route-filter 0.0.0.0/0
  exact` and `term 1 then preference 15`.

The article uses all four in its working lab configuration on IKED. This
check cannot confirm or refute them; the first pair may be a catalog gap for a
non-IKED vSRX.

## Not covered

IKE negotiation with an SSE POP, identity match against the portal, DPD and
VPN-monitor timers, `verify-path` gating, NAT-T, fail-open sessions,
the SD template, and every release other than 26.2R1.7.
