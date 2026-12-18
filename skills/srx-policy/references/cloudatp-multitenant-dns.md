# Multi-tenant CloudATP DNS filtering on SRX

Use this reference when several tenants (or business units) behind one SRX each need
their own DNS block list, their own API access, and their own visibility of what was
blocked. It extends the SecIntel guidance in `SKILL.md`; for feeds you host yourself
over HTTPS use `srx-dynamic-ip-feed` instead.

Source: "SRX/CloudATP Multi-Tenant DNS Filtering", Karel Hendrych, HPE TechPost,
2024-12-28,
https://techpost.hpe.com/articles/srxcloudatp-multi-tenant-dns-filtering/article/
(lab release in the article: Junos 24.2R1-S1). Credited with permission.

## Model

- One CloudATP **root realm** (MSSP style) holds the enrolled SRX. Each tenant gets a
  **subordinate realm**, created like any realm and then attached under Misc
  Configuration > Realm Management of the root realm.
- Enrolment also lists each routing instance as a device. In the root realm, map each
  tenant's routing instance (virtual router) to that tenant's realm.
- Each tenant realm issues its own **application token** (Administration > Application
  Tokens). The token loads that tenant's DNS feed through the Threat Intelligence Open
  API, so tenants cannot edit each other's lists. A tenant admin sees only its realm.
- On the SRX each tenant has: a virtual-router routing instance, a zone for its
  ingress interface, a SecIntel DNS profile that names that tenant's feed, and a
  firewall policy that references the SecIntel policy. The SRX keeps the routing
  instance as an extra dimension of each feed (shown as `Vrf name`).
- The default route can be imported one way from a common instance
  (`instance-import`) so tenants share one source-NAT'd internet zone.

## Licence and enrolment

- Needs a **Premium** CloudATP entitlement tied to the SRX serial number (for vSRX,
  the software serial of the ATP licence). A vSRX security-subscription trial is
  enough for a lab. Without it the API feeds and the realm mapping are unavailable.
- Enrol the SRX with the CloudATP enrolment command from the CloudATP portal (the
  article shows it as a screenshot). Enrolment installs the AppID signature
  database, the CA profiles and the SSL, advanced-anti-malware and
  security-intelligence service configuration. Review the resulting diff.
- Select the realm region on the global CloudATP page that matches the Juniper
  account.

## Loading a tenant feed (off-box, not part of this skill's files)

The article uses `curl` against the Threat Intelligence Open API: POST a text file of
`domain,threat-level` lines to the tenant's DNS feed name, authenticating with the
tenant's token as a bearer header; DELETE removes the feed. The patch method is the
recommended production path; recreate-the-feed is the lab shortcut. Keep each token
in a per-tenant file with mode 600; never place a token in a repository or a ticket.

## SRX configuration

```text
set services security-intelligence profile <tenant> category DNS
set services security-intelligence profile <tenant> rule 1 match feed-name <tenant-feed>
set services security-intelligence profile <tenant> rule 1 match threat-level 10
set services security-intelligence profile <tenant> rule 1 then action block drop
set services security-intelligence profile <tenant> rule 1 then log
set services security-intelligence policy <tenant> DNS <tenant>

set security policies from-zone <tenant-zone> to-zone <common-zone> policy <tenant> then permit application-services security-intelligence-policy <tenant>

# only if the Juniper DNS feed is used by no profile
set services security-intelligence global-disable-feed feed-name global_dns

# data-plane channel to CloudATP when the internet path is a non-default routing instance
set services advanced-anti-malware connection source-interface <common-interface>
set security log report
```

Notes: `block drop` silently drops the query (client times out); the article also
shows sinkhole as an option. Allowed queries for non-existent names still return
NXDOMAIN. Apply the same pattern per tenant with its own profile, feed name and
policy.

### Encrypted DNS

DoH and DoT bypass this filter. Either intercept, or reject the AppID
meta-application `junos:DNS-ENCRYPTED` ahead of the permit so clients fall back to
plain DNS. That needs `dynamic-application` matching, so AppID signatures must be
installed (see `platform-and-licensing.md`), and the reject rule must precede the
permit that carries the SecIntel policy.

## Verification

```text
show services security-intelligence category summary
show services security-intelligence category detail category-name DNS feed-name <tenant-feed>
show services security-intelligence dns-statistics profile <tenant>
show security log report in-detail dns threat-severity 10
show services advanced-anti-malware status
```

- `category summary`: the tenant feed is listed with the expected `Vrf name`, object
  count, `Update status: Store succeeded`, `Status: Active`.
- From a tenant client, a listed domain times out while an unlisted domain resolves.
- `dns-statistics`: the Drop and Log counters rise per query type.
- `advanced-anti-malware status`: control and service plane `Connected` and the
  expected realm. If the CloudATP portal shows no logs, check this first.

## Evidence

Commit-checked on vSRX 26.2R1.7, 2026-12-18 (device `bench-vsrx-inet`, commit check
only, nothing committed, no enrolment):

- SecIntel DNS profile with `feed-name`, `threat-level`, `block drop`, `log`: valid.
- `policy <tenant> DNS <tenant>` (hierarchy `policy { DNS { <profile>; } }`): valid as
  XML. The set-format line was refused by the MCP ("not in the API catalog"; the
  catalog models it as `policy <name> category-profiles <DNS> profile-name`, which
  gave a device syntax error as a set line). Use `show | display set` on the target
  release for the exact spelling.
- `global-disable-feed feed-name global_dns`, `advanced-anti-malware connection
  source-interface` and `security log report`: valid.
- `security-intelligence-policy` under a zone-pair policy: accepted structurally; the
  check failed only with "Security zone must be defined" for the absent test zones.
- `match dynamic-application junos:DNS-ENCRYPTED`: failed with "Dynamic application or
  group (junos:DNS-ENCRYPTED) not found" because the vSRX has no AppID signature
  package installed; this is an environment gap, not a syntax error.
- [unverified on vSRX: CloudATP enrolment, realm mapping, API feed load and live
  blocking; they need a Premium licence and cloud enrolment.]
