# IKE Peer Blocklists (Junos 23.4+)

Revoke one lost or compromised spoke under a shared or seeded PSK without
re-keying every spoke. Source: Karel Hendrych, "SRX AutoVPN / PSK with Linux
strongSwan", HPE TechPost, 2024-07-30 (see `source-index.md`). The article
introduces the feature as part of Junos 23.4 IKE DoS/DDoS handling and
demonstrates it on an IKED-enabled vSRX.

## Why

With a shared or seeded PSK, every spoke whose IKE ID matches the hub's
`dynamic hostname` suffix can connect. A stolen device keeps working until the
PSK changes everywhere. A blocklist rule rejects a specific IKE ID at the hub
instead. Plain IP filtering does not help: AutoVPN spokes are dynamically
addressed, so an address does not map to an IKE ID.

## Syntax (from the article)

```
set security ike blocklists block-1 rule 1 description "device lost"
set security ike blocklists block-1 rule 1 match id-type hostname
set security ike blocklists block-1 rule 1 match id-pattern spoke-01.autovpn-01.example
set security ike blocklists block-1 rule 1 then discard
set security ike policy ike-pol-1 blocklist block-1
```

- The blocklist takes effect only when bound to the IKE **policy** the hub
  gateway uses (`security ike policy <name> blocklist <name>`).
- `id-type hostname` plus `id-pattern <fqdn>` was the demonstrated match. Other
  `id-type` values and wildcard patterns are [unverified]; test before relying
  on them.
- The article clears the existing IKE SA and shows the spoke's next attempt
  refused. An established SA is not assumed to drop on commit; clear it
  (`clear security ike security-associations <peer-ip>`, never without the peer, and with
  approval) after committing [unverified on
  vSRX; the article does this step].

## Evidence on a blocked attempt

Log events (article):

```
IKE_GATEWAY_PEER_BLOCKED: ... Negotiation-Phase: AUTH, IKE-Gateway: <gw>, Remote-ID: <id>, ID-Type: hostname, Blocklist: block-1, Rule: 1
IKE_GATEWAY_PEER_FAILED: ... Reason: Blocklisted
```

Operational commands (article):

```
show security ike peers blocked
show security ike peers statistics      # Blocked column per gateway
```

`peers blocked` lists index, time blocked, peer address, role, gateway name and
`blocklist (rule)`.

## Limits and operating notes

- A blocklist revokes an **IKE ID**, not the secret. The compromised
  ID/PSK pair stays valid unless the PSK (and its seeded derivatives) change
  everywhere, so removing the rule re-admits the thief. Re-introduce the replacement device under a
  **new IKE ID** (for example `spoke-01-2.<domain>`). Reusing the old ID needs
  the blocklist entry removed and a full PSK refresh.
- Under PKI the blocklist is a temporary measure that can cover the window before
  certificate revocation takes effect; revocation remains the permanent fix.
- Keep a rule description (ticket, date) so entries can be audited and retired.
- Changing the blocklist is a hub configuration change: obtain approval and keep
  rollback (`commit confirmed`) per the repository safety rules.

## Lab check

commit-checked on vSRX 26.2R1.7, 2026-12-18 (device `lab-vsrx-1`, commit
check only, nothing committed, placeholder secrets):

| Item | Result |
|---|---|
| `security ike blocklists block-1 rule 1 ...` and `policy ... blocklist` (article form) | Refused by the MCP before reaching the device: "configuration paths not in the junos-es 26.2 API catalog". Not worked around. |
| `security ike blocklists blocklist block-1 rule 1 ...` (the MCP catalog's form) | Reached the device: "syntax error". |
| `show security ike peers blocked` | "syntax error, expecting <command>". |
| Operational commands and log events above | Taken from the article only. |

The lab vSRX lists no IKE package in `show version`. It appears to run without
the `junos-ike` (iked) package, which the article's setup uses and which this
feature needs. Both config forms failing, and the show command being missing,
are therefore evidence about that lab box, not about the syntax. The article's
`blocklists block-1` form (the list keyword hidden in the CLI, as with
`from-zone ... policy`) is the source syntax. [unverified on a device with
junos-ike]: confirm with `?` completion on your release before deploying.
