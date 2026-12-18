# SRX user firewall with a ClearPass identity feed

Use this reference when a rule must match a user or role (`source-identity`)
instead of an IP address, and Aruba ClearPass is the identity source. The ClearPass
side (install, licensing, REST API) is covered by the `clearpass-proxmox-deploy`
skill; this note covers only the SRX side and how to prove it works.

Source: "802.1X Integration Guide", Daniel McNulty, HPE TechPost, 2026-11-02,
https://techpost.hpe.com/articles/802.1x-integration-guide/article/ (section "HPE
Networking SRX user firewall integration"). The article gives an outline only and
tells the reader to confirm exact syntax for their Junos version; the syntax below
comes from the Junos configuration catalog and the vSRX check, not from the article.

## How it works

1. The SRX integrated user firewall matches `source-identity` in security policy.
2. It needs a feed of IP-to-user-to-role mappings. ClearPass supplies it by pushing
   session data to the SRX web API after a successful authentication.
3. **Direction: ClearPass connects out to the SRX.** The SRX does not poll ClearPass
   for this feed. Address reachability and `host-inbound-traffic` must therefore
   allow the ClearPass management address to reach the SRX web API port.
4. The client IP is learned by ClearPass from RADIUS accounting, so the access layer
   (wireless controller or switch) must send accounting to ClearPass. No accounting
   means no IP-to-user mapping to push.

An SRX-initiated query to ClearPass for a single address also exists
(`user-query`, `request services user-identification authentication-source
aruba-clearpass user-query address <ip>`). It is a separate mode and is not what the
article describes.

## SRX side

Placeholder values only. Stage, review the diff, then `commit confirmed`; do not
commit without approval.

```text
# Web API service and a dedicated feed user (ClearPass authenticates as this user)
set system services webapi user cp-feed
set system services webapi user password "<webapi-password>"
set system services webapi client <clearpass-mgmt-ip>
set system services webapi https port 8443
set system services webapi https default-certificate     # lab only; use pki-local-certificate in production

# Let the ClearPass address reach the web API on the receiving zone
set security zones security-zone <zone> host-inbound-traffic system-services webapi-ssl

# Accept the ClearPass feed as an identity source
set services user-identification authentication-source aruba-clearpass authentication-entry-timeout 60
set security user-identification authentication-source aruba-clearpass priority 160
```

Notes:

- `webapi client` restricts which source addresses may call the API; list only the
  ClearPass address.
- Each identity source needs a unique `priority` (larger number = lower priority,
  0 disables). Commit fails when two sources collide. On the vSRX, 150 collided with
  firewall-authentication and 120 with secure-web-gateway; 160 was accepted. Check
  the priorities already in use before picking one.
- `webapi` (the push endpoint) is distinct from `web-management` (J-Web). The article
  names the SRX web API; do not enable J-Web just for this feed.
- The webapi user line is a container (`user`, `user-name`, `password`). The MCP
  set-format catalog rejected the `set ... webapi user cp-feed` spelling, while the
  same data checked valid as XML, so copy the exact spelling from `show | display set`
  on your release.

## ClearPass side (pointer only)

In ClearPass: Administration > External Servers > Endpoint Context Servers, add the
HPE Networking SRX type pointing at the SRX with the web API credentials; create an
enforcement profile that posts session data to it; attach it to the enforcement
policy so it fires on successful authentication. Details belong to
`clearpass-proxmox-deploy` and the source article.

## Verify before writing identity rules

Write no `source-identity` rule until the SRX has learned entries. A rule written
against an empty table looks correct and never matches.

```text
show services user-identification authentication-table authentication-source aruba-clearpass
show services user-identification authentication-table authentication-source all user <user-name>
show services user-identification authentication-source aruba-clearpass user-query status
show services user-identification authentication-source aruba-clearpass user-query counters
show security policies hit-count
```

Expected: after a test user authenticates (802.1X plus accounting), the first command
lists that user's IP and roles. If the table is empty, work back through: ClearPass
enforcement profile fired (Access Tracker), ClearPass can reach the web API port
(zone `webapi-ssl`, `webapi client`, certificate trust), web API credentials match,
priority and source are configured, accounting reaches ClearPass.

## Policy

```text
set security policies global policy ALLOW-EMPLOYEE-WEB match source-address <net-object>
set security policies global policy ALLOW-EMPLOYEE-WEB match destination-address any
set security policies global policy ALLOW-EMPLOYEE-WEB match application junos-https
set security policies global policy ALLOW-EMPLOYEE-WEB match source-identity <role-or-user>
set security policies global policy ALLOW-EMPLOYEE-WEB then permit
set security policies global policy ALLOW-EMPLOYEE-WEB then log session-close
```

Place identity rules by the usual order rules (specific before general) and keep the
default deny. Identity entries age out (`authentication-entry-timeout`), so a user
who has not re-authenticated falls through to the next rule; test that fall-through.

## Evidence

Commit-checked on vSRX 26.2R1.7, 2026-12-18 (device `bench-vsrx-inet`, commit check
only, nothing committed):

- `authentication-source aruba-clearpass` entry timeout and priority 160: valid.
  Priorities 150 and 120: rejected (collision messages above).
- Global policy with `match source-identity <role>`: valid.
- `webapi-ssl` host-inbound service on a zone: valid.
- webapi user, client, https port and `default-certificate`: valid as XML. The set
  spelling of `webapi user <name>` was refused by the MCP ("not in the API catalog")
  and a raw `user user-name` set line returned a syntax error. [unverified on vSRX:
  set-format spelling of the user statement]
- Show commands are from the Junos operational catalog for 26.2; no live ClearPass
  push or learned entries were tested. [unverified on vSRX: end-to-end feed]
