# Native IKEv2 (Android) on SRX: annotated template

De-identified skeleton paraphrased from the Android article (Karel Hendrych,
2025-04-13; vSRX 3.0 with IKED). Statement shapes marked "commit-checked" were
accepted by vSRX 26.2R1.7 (see `vsrx-commit-check-2026-12-18.md`); the rest are
not verified here. All values are placeholders: addresses use documentation
ranges, secrets use angle brackets. Adapt, do not paste.

## RADIUS side (any RADIUS server; the source used FreeRADIUS)

- Define the SRX as a client with `<RADIUS-SECRET>`.
- Authorize the IKE-ID as the username. The password is the
  `config-payload-password` set on the SRX gateway, not the end user's.
- One entry per IKE-ID, or a bulk rule per suffix such as `*@<suffix>`. Prefer
  LDAP or SQL as the number of users grows.
- With an EAP-TLS-capable RADIUS server the SRX forwards transparently for
  EAP-TLS clients (for example strongSwan).
- RADIUS may also return the client's address, overriding the local pool.

## Access profile and pools (commit-checked)

```
set access profile <profile> authentication-order radius
set access profile <profile> address-assignment pool <pool-v4>
set access profile <profile> address-assignment inet6-pool <pool-v6>
set access profile <profile> radius-server <RADIUS-IP> secret "<RADIUS-SECRET>"
set access profile <profile> radius-server <RADIUS-IP> routing-instance <vr>
set access address-assignment pool <pool-v4> family inet network 198.51.100.0/24
set access address-assignment pool <pool-v4> family inet range r1 low 198.51.100.2
set access address-assignment pool <pool-v4> family inet range r1 high 198.51.100.200
set access address-assignment pool <pool-v4> family inet xauth-attributes primary-dns 192.0.2.53/32
set access address-assignment pool <pool-v6> family inet6 prefix 2001:db8:141::/64
set access address-assignment pool <pool-v6> family inet6 range r2 low 2001:db8:141::2/128
set access address-assignment pool <pool-v6> family inet6 range r2 high 2001:db8:141::ff/128
set access address-assignment pool <pool-v6> family inet6 xauth-attributes primary-dns-ipv6 2001:db8::53
```

The `radius-server ... routing-instance` line is in the source and was not
part of the vSRX check.

## IKE and IPsec proposals

Android offers DH 14 and 16, AES-GCM or AES-CBC with SHA-2, and no PFS.

```
# PSK flavour (proposal commit-checked; seeded policy rejected on vSRX)
set security ike proposal ra-psk authentication-method pre-shared-keys
set security ike proposal ra-psk dh-group group16
set security ike proposal ra-psk encryption-algorithm aes-256-gcm
set security ike proposal ra-psk lifetime-seconds 57600
set security ike policy ra-psk-policy proposals ra-psk
set security ike policy ra-psk-policy seeded-pre-shared-key ascii-text "<PSK-SEED>"

# Certificate flavour (commit-checked)
set security ike proposal ra-rsa authentication-method rsa-signatures
set security ike proposal ra-rsa dh-group group16
set security ike proposal ra-rsa encryption-algorithm aes-256-gcm
set security ike policy ra-rsa-policy proposals ra-rsa
set security ike policy ra-rsa-policy certificate local-certificate <CERT-ID>

# ESP: no perfect-forward-secrecy line for Android
set security ipsec proposal ra-esp protocol esp
set security ipsec proposal ra-esp encryption-algorithm aes-256-gcm
set security ipsec proposal ra-esp lifetime-seconds 3900
set security ipsec policy ra-esp-policy proposals ra-esp
```

The source sets the IKE lifetime so the client initiates rekeying; the
client's own timers are fixed at one hour.

## Gateway, VPN and tunnel interface

One gateway and one `st0` unit per address family and per authentication
scheme; each needs its own local address.

```
set security ike gateway ra-gw-v4 ike-policy ra-psk-policy
set security ike gateway ra-gw-v4 dynamic user-at-hostname "@<suffix>"
set security ike gateway ra-gw-v4 dynamic ike-user-type group-ike-id
set security ike gateway ra-gw-v4 local-identity hostname <vpn-fqdn>
set security ike gateway ra-gw-v4 external-interface <untrust-if>.0
set security ike gateway ra-gw-v4 local-address <public-ip>
set security ike gateway ra-gw-v4 aaa access-profile <profile> config-payload-password "<CP-PASSWORD>"
set security ike gateway ra-gw-v4 version v2-only
set security ike gateway ra-gw-v4 fragmentation size 1280

set security ipsec vpn ra-vpn-v4 bind-interface st0.0
set security ipsec vpn ra-vpn-v4 ike gateway ra-gw-v4
set security ipsec vpn ra-vpn-v4 ike ipsec-policy ra-esp-policy
set security ipsec vpn ra-vpn-v4 traffic-selector ts1 term ipv4 local-ip 0.0.0.0/0
set security ipsec vpn ra-vpn-v4 traffic-selector ts1 term ipv4 remote-ip 0.0.0.0/0
set security ipsec vpn ra-vpn-v4 traffic-selector ts1 term ipv6 local-ip ::/0
set security ipsec vpn ra-vpn-v4 traffic-selector ts1 term ipv6 remote-ip ::/0
set interfaces st0 unit 0 family inet
set interfaces st0 unit 0 family inet6
set security zones security-zone vpn interfaces st0.0
set security zones security-zone <untrust> interfaces <untrust-if>.0 host-inbound-traffic system-services ike
set security flow tcp-mss ipsec-vpn mss 1400
```

Notes:

- The gateway statements were commit-checked individually on vSRX 26.2R1.7
  except `local-identity hostname` (MCP catalog refusal) and the seeded PSK
  policy (syntax error). With `group-ike-id` the vSRX commit check demands a
  seeded PSK, which it rejects; this may be the missing `junos-ike` package.
- For certificate gateways the source uses the same shape with the RSA policy,
  a different local address, and a different `st0` unit.
- Place the `vpn` zone policies deliberately: the source permitted any
  destination for lab convenience. Replace with least-privilege rules via
  `srx-policy`.
- PKI: keep the CA profile outside any group you may deactivate. Server
  certificate DNS SAN must equal the address the client connects to; client
  certificate email SAN must equal the IPsec identifier.

## Client entries (Android)

- PSK: server address equals the SRX local address; IPsec identifier equals
  the IKE-ID; PSK is the per-user seeded value.
- RSA: install the CA (DER) and the user's key and certificate from PKCS#12;
  IPsec identifier equals the certificate's email SAN.
- Native MSCHAPv2 is not recommended (padding issue); on Samsung devices EAP-TLS
  and different DH groups may apply.

## strongSwan baseline (debug a server before blaming the phone)

A Linux strongSwan client against the same gateway isolates server faults. Use
specific remote selectors rather than `0.0.0.0/0` so the test host keeps its
management path, request both address families through config payload, set
`rekey_time` near the SRX IKE lifetime, and set `dpd_delay`. Use
`swanctl --initiate --child <name>` and read the IKE_AUTH exchange for the
selected proposal and assigned addresses. Seeded PSKs are read from the SRX per
user and must be kept out of tickets and chat.
