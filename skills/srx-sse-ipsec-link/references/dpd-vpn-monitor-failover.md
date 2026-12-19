# DPD, VPN monitor and route-preference skeleton

Annotated, paraphrased skeleton of the article design. Documentation
addresses and placeholders only; adapt, do not paste. Policies shown permit
any for brevity: replace with `srx-policy` rules.

## Naming used here

- `vr`: instance with the peer-facing interface `<WAN-IF>` and the internet
  default route.
- `vr-sse`: instance with client interface `<LAN-IF>`, `st0.0` (primary POP,
  preference 5), `st0.1` (backup POP, preference 10), and the optional
  fail-open import (preference 15).
- Peers: `<POP1-PEER-n>` (2 in the article), `<POP2-PEER-n>` (4 in the article).

## IKE

```
set security ike proposal sse-prop authentication-method pre-shared-keys
set security ike proposal sse-prop dh-group group20
set security ike proposal sse-prop encryption-algorithm aes-256-gcm
set security ike proposal sse-prop lifetime-seconds 28800
set security ike policy sse-pol proposals sse-prop
set security ike policy sse-pol pre-shared-key ascii-text "<PSK>"
set security ike gateway pop1 ike-policy sse-pol
set security ike gateway pop1 address <POP1-PEER-1>
set security ike gateway pop1 address <POP1-PEER-2>
set security ike gateway pop1 dead-peer-detection interval 5
set security ike gateway pop1 dead-peer-detection threshold 5
set security ike gateway pop1 local-identity user-at-hostname "<LOCAL-IKE-ID>"
set security ike gateway pop1 remote-identity hostname <SSE-PEER-FQDN>
set security ike gateway pop1 external-interface <WAN-IF>.0
set security ike gateway pop1 local-address <WAN-IP>
set security ike gateway pop1 version v2-only
```

Repeat for `pop2` with its peers. Peers are tried in order, up to five. The
remote identity value comes from the SSE portal documentation.

## IPsec, VPN monitor and tunnel interfaces

```
set interfaces st0 unit 0 family inet
set interfaces st0 unit 1 family inet
set security ipsec vpn-monitor-options interval 5
set security ipsec vpn-monitor-options threshold 6
set security ipsec proposal sse-esp encryption-algorithm aes-256-gcm
set security ipsec proposal sse-esp lifetime-seconds 3600
set security ipsec policy sse-ipsec perfect-forward-secrecy keys group20
set security ipsec policy sse-ipsec proposals sse-esp
set security ipsec vpn pop1 bind-interface st0.0
set security ipsec vpn pop1 vpn-monitor source-interface <LAN-IF>.0
set security ipsec vpn pop1 vpn-monitor destination-ip <MONITOR-IP>
set security ipsec vpn pop1 vpn-monitor verify-path destination-ip <MONITOR-IP>
set security ipsec vpn pop1 ike gateway pop1
set security ipsec vpn pop1 ike ipsec-policy sse-ipsec
set security ipsec vpn pop1 establish-tunnels immediately
```

Same for `pop2` on `st0.1`. `<MONITOR-IP>` is any reliable address reachable
through the tunnel; the article used the SRX's own public address because the
POP translates the probe back.

## Zones, probe-reply policy, MSS

```
set security zones security-zone sse interfaces st0.0
set security zones security-zone sse interfaces st0.1
set security zones security-zone untrust interfaces <WAN-IF>.0 host-inbound-traffic system-services ike
set applications application ICMP-echo-reply protocol icmp
set applications application ICMP-echo-reply icmp-type echo-reply
set security policies from-zone sse to-zone trust policy vpn-mon match source-address any
set security policies from-zone sse to-zone trust policy vpn-mon match destination-address any
set security policies from-zone sse to-zone trust policy vpn-mon match application ICMP-echo-reply
set security policies from-zone sse to-zone trust policy vpn-mon then permit
set security flow tcp-mss ipsec-vpn mss 1350
```

## Routing and optional fail-open

```
set routing-instances vr instance-type virtual-router
set routing-instances vr interface <WAN-IF>.0
set routing-instances vr routing-options static route 0.0.0.0/0 next-hop <WAN-GATEWAY>
set routing-instances vr-sse instance-type virtual-router
set routing-instances vr-sse interface <LAN-IF>.0
set routing-instances vr-sse interface st0.0
set routing-instances vr-sse interface st0.1
set routing-instances vr-sse routing-options static route 0.0.0.0/0 qualified-next-hop st0.0 preference 5
set routing-instances vr-sse routing-options static route 0.0.0.0/0 qualified-next-hop st0.1 preference 10
```

Fail-open only, a policy-statement matched from instance `vr` for
`0.0.0.0/0 exact` with `then preference 15` and `accept`, a final term that
rejects, and `set routing-instances vr-sse routing-options instance-import
<policy>`. Omit all of it for fail-closed. The route-filter and
`then preference` terms were refused by the MCP catalog on vSRX
[unverified on vSRX]; the policy shape without them is valid.

## Timers

| Mechanism | Setting | Result in the article |
|---|---|---|
| DPD | interval 5, threshold 5 | about 30 s to declare a peer dead and try the next peer |
| VPN monitor | interval 5, threshold 6 | about 35 to 40 s; default about a minute |

Because VPN monitor is slower than DPD, DPD acts first and moves within the
POP; only if the whole POP fails does the monitor withdraw the route.

## Failure tests (lab only, with approval)

1. **One peer dead in a POP**: drop that peer's traffic. Expected: DPD
   declares it dead after about 30 s, `IKE_GATEWAY_DPD_PEER_DEAD` and
   `IKE_VPN_UP_ALARM_USER` logs for the next peer, traffic briefly detours
   through the backup POP.
2. **POP failure by monitor**: also drop the probe replies. Expected: SA stays
   with monitor flag `V`, `st0.0` route removed, backup route active.
3. **Both POPs down**: expected `SNMP_TRAP_LINK_DOWN` for both units and the
   preference-15 route (if configured) carrying sessions out of `<WAN-IF>`
   with source NAT.
4. **Revert**: remove the block; the primary route returns.

The article created the blocks with a Junos group holding a stateless filter
on the WAN interface, a stateful `untrust` to `junos-host` deny for the
probe source, and `power-mode-disable`. Do this only in a lab.

## SD template shape

Variables per VPN: name, peer address list, local identity, WAN and client
interfaces, tunnel unit, zones, virtual router, route preference; global:
PSK, optional DPD and VPN-monitor timers; optional fallback import policy,
instance and preference. The output is the same `set groups ...` statements as
above, with `apply-groups` last. Link to the article for the template; do not
copy it.
