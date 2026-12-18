# Verification

Read-only checks for inline IPsec on an SRX4700. None changes configuration.
Output shapes come from the HPE TechPost articles (see `source-index.md`) and
were **not** reproduced by this skill; compare structure, not exact numbers.

Contents:

- [Order of checks](#order-of-checks)
- [Licence](#licence)
- [IKE and IPsec SAs](#ike-and-ipsec-sas)
- [Tunnel-up log](#tunnel-up-log)
- [Flow sessions and offload counters](#flow-sessions-and-offload-counters)
- [MACsec](#macsec)
- [Rates](#rates)
- [Slice distribution](#slice-distribution)
- [Reading failures](#reading-failures)
- [After a change](#after-a-change)

## Order of checks

1. Licence, then SAs, then offload flags, then sessions, then counters, then
   slices. A later check is meaningless if an earlier one fails.
2. For nested designs, check the outer tunnel before the inner one.

## Licence

```
show system license
```

Expect an `Inline IPsec` row with installed 1 and a `SOF Throughput Capacity`
row of 700 (maps to the 250 Gbps tier) or 1400 (maps to 500 Gbps). A missing
Inline IPsec row means the licence is not installed: treat offload as not
expected.

## IKE and IPsec SAs

```
show security ike security-associations
show security ipsec security-associations
show security ipsec security-associations detail
show security ipsec security-associations extensive | match offload
```

Expect, per tunnel, one pair of directions (a `<` and a `>` line) with
`ESP:aes-gcm-256`, and in the detail or extensive view:

- `Hardware Offloaded: Yes` on every CHILD SA. A nested design shows two SA
  pairs (inner and outer).
- `Quantum Secured: Yes` when a PPK profile is applied and negotiated.
- Extended sequence numbers and the 4096 replay window listed in the detail
  view when configured.

An SA that is up but lacks `Hardware Offloaded: Yes` is running on the slow
path. Look for a non-GCM proposal, a missing licence or an old release.

## Tunnel-up log

```
show log messages | match IKE_VPN_UP_ALARM_USER
```

The message for each tunnel ends with `Service Offload: Yes` when the tunnel is
service offloaded. It also names the VPN, gateway, tunnel id and `st0` unit,
so it shows which of the two nested tunnels it refers to.

## Flow sessions and offload counters

```
show security flow session
show security flow statistics
show security monitoring
show security ipsec statistics
```

- Single tunnel: one session for the clear-text flow, in on the LAN interface,
  out on the `st0` unit.
- Nested: the enclave session (in on the enclave interface, out on the inner
  `st0`) **and** an `esp` session between the inner peers (in on the
  outer-trust unit, out on the outer `st0`), matched by the outer policy.
- `Services-offload packets processed` should grow during traffic.
- `show security monitoring` should show low CPU with the flow table nearly
  empty of per-packet work. `show security ipsec statistics` should show zero
  replay, authentication, decryption and TS check errors.

## MACsec

```
show security macsec connections
```

Per protected interface or unit expect the intended cipher suite (for example
`GCM-AES-XPN-256`), `Encryption: on`, outbound and inbound secure channels and
a secure association with `Status: inuse`. The outgoing packet number should be
increasing. If a unit never shows a secure association, check key-server
priorities, matching CKN and CAK, and, behind a MACsec-aware transport device,
`eapol-address lldp-multicast`.

## Rates

```
monitor interface traffic
```

Press the key for packet and for bit-rate views. For a clear-text flow the
`st0` unit carries the clear-text rate and the physical interface a higher
rate by the encapsulation overhead. In a nested lab every interface and tunnel
sees both directions, so the SRX shows about twice the tester's packet rate.

## Slice distribution

```
request pfe execute target fpc1 command "show jnh security ipsec sadb table"
```

This is a **hidden** command: read-only, but not a documented interface, and
the output format may change between releases. The FPC number is the one that
hosts the interfaces; the source lab used `fpc1`. Expect a row per SA direction
with `Slice-number` 0 or 1, and slice SA counts that match, with SAs assigned
round-robin. Two tunnels (four SA rows) should land two per slice.

If all SAs sit on one slice, suspect **licence eligibility**: a licence may be
present without the 1,400 Gbps offload capacity, so one crypto engine is
active. Re-check `show system license` before debugging IKE or routing.

## Reading failures

| Symptom | First suspect |
|---|---|
| Tunnel up, no `Hardware Offloaded: Yes` | Non-GCM proposal, licence, release below 25.2R1 |
| One slice only | Licence tier or SOF capacity (700 vs 1,400 class) |
| Inner tunnel will not establish | Outer SA down, outer policy missing `junos-ike` or `ESP`, wrong /32 addresses, no `ESP` application |
| Inner tunnel flaps under load | MTU, replay window or ESN missing, outer ESP not service offloaded (release) |
| ESP session absent | Outer policy not matching, inner IKE failing |
| MACsec never establishes | CKN/CAK mismatch, key-server priority tie, MKA consumed by transport device |
| Replay errors | Anti-replay window not enlarged, ESN absent, reordering across paths |

## After a change

After any approved commit: confirm the `commit confirmed` timer, run the checks
above, then confirm the commit only after the tunnel, offload flags and a
clear-text traffic test pass. If any check fails, let the timer roll back or
roll back explicitly, then diagnose from the console.
