# Juniper Secure Connect with JIMS and a tenant VRF

De-identified outline paraphrased from "SRX Secure Fabric Entry Point" (Karel
Hendrych, 2026-03-04; Junos 25.4R1.12 on vSRX 3.0, JIMS 1.7.1). Items marked
"commit-checked" parsed on vSRX 26.2R1.7; everything else is the author's lab
result and unverified here.

## Common (all tenants)

- Host-inbound on the internet-facing interface: `https`, `tcp-encap`, `ike`
  (commit-checked as zone host-inbound services).
- `system services web-management https` with a server certificate, bound to
  the management interface, and one `virtual-domain <tenant-fqdn>` per tenant
  with the tenant's certificate. The vSRX check reports
  "web-management must be enabled for remote-access" without it.
- **Keep the J-Web admin login off the internet-facing interface.** Name the
  management interface with `system services web-management https interface`:
  [Juniper's secure web access page](https://www.juniper.net/documentation/us/en/software/junos/user-access/topics/topic-map/secure-web-access-remote-management.html)
  says HTTPS without a named interface is enabled on all interfaces. Do not
  treat that binding as proof: with `https` host-inbound open for Secure
  Connect, a [Juniper Community
  thread](https://community.juniper.net/discussion/how-to-restrict-j-web-access-fonly-from-interface-configured-under-system-services-web-management-on-firewall-configured-with-juniper-secure-connect)
  reports J-Web still reachable from untrust. Treat it as unverified: one user
  report, seen here only as a search summary (the link redirected on
  2027-01-01), not confirmed by Juniper documentation or tested here.
- **Required outside test** before production and after each change to web
  management, host-inbound or Junos release: from a host outside the untrust
  interface, browse to `https://<untrust-address>/` and each tenant FQDN. No
  J-Web administrator login may appear. If one does, do not go live; with
  approval, remove the exposure and test again.
- `security tcp-encap profile <name>` with an SSL termination profile and
  server certificate (the `log` option was commit-checked); the same profile
  for all tenants. To exercise the TCP fallback, block UDP 500 and 4500
  upstream, not with an on-box filter.
- IKE proposal RSA, group 20, AES-256-GCM (commit-checked); IPsec proposal
  AES-256-GCM with PFS group 20 (commit-checked). The source allows relaxing
  the DH group on platforms without hardware DH.
- `set security flow tcp-mss ipsec-vpn mss 1350` (conservative; source value).
- JIMS connection (commit-checked):

```
set services user-identification identity-management connection connect-method https
set services user-identification identity-management connection port 8443
set services user-identification identity-management connection primary address <JIMS-IP>
set services user-identification identity-management connection primary client-id <client-id>
set services user-identification identity-management connection primary client-secret "<JIMS-SECRET>"
set services user-identification identity-management connection primary routing-instance <mgmt-instance>
set services user-identification identity-management batch-query query-interval 5
```

The `routing-instance` line is in the source and was not part of the vSRX
check. Default poll interval is 5 seconds; the source lowers it only for demos.
**Validate the JIMS server certificate.** The source says validation is off by
default (not confirmed on a vendor page). Without it, whatever answers at the JIMS
address can collect the client secret and supply user-to-IP mappings that
`source-identity` policies trust. Enable it before production: JIMS needs a custom CA
and the SRX needs the matching CA (source Appendix 2). The exact statements were not
verified here; take them from your release (`set services user-identification
identity-management connection primary ?`), `commit check`, and do the same for a
secondary. If it is left off, record that as an accepted risk.

## Per tenant

```
set interfaces st0 unit <n> family inet address <tunnel-ip>/24
set security zones security-zone <t>-vpn interfaces st0.<n>
set security zones security-zone <t>-vrf vrf <t>

set access profile <ap> authentication-order radius
set access profile <ap> address-assignment pool <pool>
set access profile <ap> radius-server <RADIUS-IP> secret "<RADIUS-SECRET>"
set access profile <ap> radius-server <RADIUS-IP> timeout 60

set security ike policy <pol> proposals <rsa-proposal>
set security ike policy <pol> certificate local-certificate <CERT-ID>
set security ike gateway <gw> ike-policy <pol>
set security ike gateway <gw> dynamic user-at-hostname "@<suffix>"
set security ike gateway <gw> dynamic ike-user-type shared-ike-id
set security ike gateway <gw> external-interface <untrust-if>.0
set security ike gateway <gw> aaa access-profile <ap>
set security ike gateway <gw> aaa use-routing-instance-address
set security ike gateway <gw> version v2-only
set security ike gateway <gw> fragmentation size 1200
set security ike gateway <gw> tcp-encap-profile <tcp-encap-profile>

set security ipsec vpn <vpn> bind-interface st0.<n>
set security ipsec vpn <vpn> ike gateway <gw>
set security ipsec vpn <vpn> ike ipsec-policy <ipsec-policy>
set security ipsec vpn <vpn> traffic-selector ts1 local-ip <tenant-resource-prefix>
set security ipsec vpn <vpn> traffic-selector ts1 remote-ip 0.0.0.0/0

set security remote-access profile <tenant-fqdn> ipsec-vpn <vpn>
set security remote-access profile <tenant-fqdn> access-profile <ap>
set security remote-access profile <tenant-fqdn> client-config <cc>
set security remote-access profile <tenant-fqdn> options user-domain <ad-domain>
set security remote-access client-config <cc> connection-mode always
set security remote-access client-config <cc> dead-peer-detection interval 10
set security remote-access client-config <cc> dead-peer-detection threshold 5
set security remote-access client-config <cc> no-eap-tls
set security remote-access client-config <cc> domain-name <ad-domain>
set routing-instances <t> access address-assignment pool <pool> family inet network <net>
set routing-instances <t> access address-assignment pool <pool> family inet range r1 low <low>
set routing-instances <t> access address-assignment pool <pool> family inet range r1 high <high>
```

- RADIUS timeout is long (60 s in the source) to allow a second factor.
- `options user-domain` is the Junos 24.4 JSC/JIMS link; it was a syntax error
  on vSRX 26.2R1.7 (see the commit-check file).
- `no-eap-tls` disables the EAP-TLS method, leaving EAP-MSCHAPv2 (username and
  password checked by RADIUS), which this template's access profile expects
  ([Juniper procedure](https://www.juniper.net/documentation/us/en/software/secure-connect/secure-connect-administrator-guide/topics/task/certificate-eap-auth-mschapv2-cli-procedure.html)).
  EAP-TLS is stronger: omit the line only if you deploy client certificates.
- `credentials password` is left out on purpose: it lets the client app save the
  username and password, so anyone using an unlocked device can connect without a
  prompt. Add it only if the owner accepts that (`credentials username` saves only
  the name). Require MFA for remote access.
- Identity-aware policy:
  `set security policies from-zone <t>-vpn to-zone <t>-vrf policy <p> match source-identity "<ad-domain>\<group>"`
  (the `source-identity` match was commit-checked; remember the backslash
  escaping in set format). The source's second policy permits only ICMP and SSH
  for another group, and a final global policy logs denies. Keep it that narrow.

## Landing in the VRF

The tenant routing instance is an EVPN/VXLAN type-5 VRF with the `st0` unit as
a member. The source exports the client /32 routes learned through ARI-TS with
an export policy (`from protocol ari-ts`, `from interface st0.<n>`, then
accept, with a final reject), advertises ip-prefix-routes with VXLAN
encapsulation and a VNI, and sets a route distinguisher and `vrf-target`. The
VRF-to-zone statement itself (`security-zone <z> vrf <instance>`) was
commit-checked on a virtual-router instance; the vSRX MCP catalog refused the
literal `route-distinguisher` and `vrf-target` values, so the EVPN parts are
[unverified on vSRX]. Fabric design, underlay MTU and MNHA are in
`srx-mnha` (its evpn-t5-border-fabric reference); VRF-to-zone behaviour and
VRF-aware NAT are in `srx-mpls-in-flow`.

## Identity cascade

The source has a second SRX in the data path consume the same identities: the
entry-point SRX is the identity provider that cascades usernames to the JIMS
service, which the downstream SRX polls. That second device also uses
VRF-to-zone toward a VLAN-tagged interface. Treat it as a pattern, not a
requirement.

## Windows, AD and client notes (source observations)

- Windows Server with AD, NPS as RADIUS (PAP allowed for the initial control
  plane in a trusted out-of-band network) and LDAP for JIMS group lookups; use
  TLS-enabled LDAP in production.
- JSC clients enter the tenant FQDN as the gateway; after the first connection
  the credential-saving setting from the SRX applies.
- On 25.4 the SRX does not send the full CA chain for the JSC control plane:
  deploy intermediates and the root to clients (custom installer or MDM).
