# MNHA pair as EVPN Type-5 border for multivendor fabrics

Independently written notes. Source: James Rathbun, "Secure Active/Active
Multivendor Fabrics with MNHA", HPE TechPost, 2026-09-09,
<https://techpost.hpe.com/articles/secure-activeactive-multivendor-fabrics-with-mnha/article/>.
The article calls itself a design-thinking how-to, not a turn-key reference
design. Its lab used vSRX 25.4R1, vJunos 24.4R1.9 and Nexus 9300v 10.3.9M;
verify every claim against current Juniper documentation and the target release.

Related: `srx-mpls-in-flow` covers VRF-to-zone mapping for MPLS L3VPN in flow
mode (same `security-zone <z> vrf <vrf>` idea, different transport); use it for
VRF-aware NAT/AppID and policy-matching details that this note does not repeat.

## Model

- One MNHA SRX pair is the native EVPN Type-5 VTEP: it does its own VXLAN
  encap/decap and acts as Type-5 gateway plus NGFW for a Juniper fabric (OSPF
  underlay, iBGP RR overlay) and a Cisco NX-OS fabric (EIGRP underlay, iBGP RR
  overlay). The SRX is an eBGP peer to each fabric, with its own RDs and RTs.
- A Type-5 VTEP inspects N-S and inter-VRF E-W (once routes are leaked). It
  cannot see same-subnet or same-VRF intra-tenant traffic that the fabric
  switches or routes locally, unless the fabric redirects it (PBR/ePBR on NX-OS,
  FBF on Junos; not validated in the article).
- Type-5-only SRX has no `vtep-source-interface` and shows nothing in
  `show ethernet-switching vxlan-tunnel-end-point`; use the flow and EVPN route
  commands below.
- Attachment point (spine, border leaf, services leaf) is independent of the
  steering design. The article prefers border-leaf attachment for a summarised
  table: a spine-attached SRX learns only prefixes via Type-5 and may pick a leaf
  that does not own the host unless /32 and /128 host routes are forced into
  Type-5.
- Both fabrics decap on one shared VTEP address per node (one loopback per
  routing instance; two VTEP addresses on one lo0 unit gave only one live decap
  address). The VNI, unique across fabrics, selects the tenant VRF. Either node
  can then decap either fabric after a failure.

## Underlay ECMP

- eBGP installs one best path unless told otherwise. Dual-attach needs both
  `protocols bgp group <underlay> multipath` and a forwarding-table export policy
  with `then load-balance per-packet`. Skip either and it silently runs
  active/standby.
- Flow-mode next-hop selection ignores L4 by default: with eight flows differing
  only in TCP source port, all egressed one uplink even with a two-way composite
  next-hop. `set security flow l4-key-ecmp` (with `allow-reverse-ecmp`) split
  them. Adding L4 to the forwarding-table hash alone changed nothing. Hash
  defaults are platform-dependent; verify on the target.
- ECMP interfaces should be in the same security zone: a flow rerouted onto an
  interface in a different zone is torn down.
- Fabric port-channels carrying VXLAN need L4 in the hash too (NX-OS
  `port-channel load-balance src-dst ip-l4port-vlan`).

## IGP-to-BGP normalisation

- Type-5 next-hops are the originating leaf VTEP, so the SRX needs underlay
  reachability to every leaf VTEP. The SRX only installs equal-cost composites;
  directly attached leaves sit at metric 0, remote leaves inherit IGP cost. The
  higher-metric VTEP never reaches the FIB and decap fails: drop record
  `First path Self but not interested`.
- Normalise even when metrics currently match (a LAG member loss or cost change
  would otherwise drop a VTEP). Either set `metric 0` on the leaf's export policy
  toward the SRX for own and fabric loopbacks, or on the SRX import policy for
  VTEP prefixes. Not needed on a BGP-only underlay.

## Monitor objects: BFD versus ICMP

- SRG health is a weighted sum. Each uplink gets weight 50 with `object-threshold`
  and `srg-threshold` 100: one uplink loss does not fail over; losing both does.
- Prefer BFD (`bfd-liveliness destination-ip <ip> src-ip <ip> session-type
  singlehop interface <if> weight 50`) when the neighbour supports it. Fall back
  to `ip destination-ip <ip> weight 50` (ICMP) otherwise. ICMP cadence is fixed
  and not tunable, so tighten BGP hold-time (article: 9 s on both peers).
- Article failure tests: BFD detection under about two seconds in every scenario;
  ICMP-monitored fabric about nine seconds when a failure forces an SRG
  failover, and 9-13 s for a silent (suspend) single link failure. A
  line-protocol-up black hole is the worst case. Choose the mechanism by what the
  traffic can absorb; design so routine link loss resolves by link state.

## Zone model: before 25.4 versus 25.4+

| | Before 25.4 | 25.4+ |
|---|---|---|
| Landing zone | Shared infra zone on the decap interfaces for all tenants | Per-tenant zone bound to the VRF |
| Tenant match | `source-l3vpn-vrf-group` / `destination-l3vpn-vrf-group` in policy | Ordinary zone-pair policy |
| Config | VRF group match | `set security zones security-zone <zone> vrf <vrf>` |

- A VRF-bound zone has no interface members (`Interfaces bound: 0`,
  `Vrfs bound: 1`); an interface and a VRF are mutually exclusive on one zone.
  Membership comes from the routing instance.
- The article attributes the older model to Hendrych's "SRX EVPN/VXLAN T5
  oIPSec" and the 25.4+ model to "SRX Secure Fabric Entry Point".
- Binding applies only to traffic still carrying VXLAN/Type-5 tagging at zone
  lookup. Self-traffic (a ping to a local loopback) does not resolve through the
  VRF zone: put the diagnostic loopback in its own zone, outside the tenant CIDR,
  and write a policy for it. Seen as `Dropped by FLOW: First path Ifp in Null
  Zone`.
- NAT against VRF-bound zones was not tested; validate on your release.
- Flow trace shows the mapping: VNI to `in_vrf_id`, then
  `flow_get_vrf_zone_id_by_vrf_id`; a zone id of 0 means the lookup failed and
  the packet fell back to the interface zone.
- Cross-reference `srx-mpls-in-flow` for l3vpn vrf-group policy and VRF-to-zone
  in MPLS.

## VRF to inet.0: leaking, aggregation, conditional advertisement

- Outbound: each tenant VRF has `static route 0.0.0.0/0 next-table inet.0` and
  `vrf-table-label` for the return lookup.
- Return reachability for off-fabric sources needs tenant prefixes in inet.0.
  `instance-import` does not work between VRF and virtual-router instance types.
  Use `auto-export` with a named rib-group (`import-rib [<vrf>.inet.0 inet.0]`)
  and an import policy limited to the tenant prefix-list and `from protocol evpn`,
  ending in a reject term. Egress-initiated sessions do not need this.
- Aggregate toward the upstream with `set routing-options aggregate route <agg>
  as-path origin igp`. Without it, contributors from the fabric add an AS-SET, and
  a node lacking the same inet.0 treatment can create an asymmetric return path.
- Conditional advertisement keeps the upstream's MED aligned with SRG state:
  `policy-options condition` on the active and backup signal routes
  (`if-route-exists`), then terms with `from condition` setting a low MED when
  active and a higher MED when backup, exported to the upstream peer.
- The fabric preference and the upstream preference are separate signals; if
  they point at different nodes, traffic works one way only.

## Per-fabric primary-node pinning

- One SRG per fabric, opposite `activeness-priority`, each with `preemption`, so
  both nodes forward at once (article: SRG-3 Fabric-J primary on node A, SRG-2
  Fabric-C primary on node B). Preemption is used only for a deterministic
  fabric-to-node mapping; it brings failback churn, and each node must be sized to
  carry both fabrics.
- Signal routes live in the master table; the Type-5 export evaluates inside the
  VRF, so the SRG state cannot gate the Type-5 community dynamically. The article
  therefore tags each node's Type-5 routes statically (unconditional active or
  backup community per fabric) and sets local-preference on the border leaves by
  community (Junos policy; NX-OS community-list plus inbound route-map).
- Tenant-to-tenant leaks use vrf-export/vrf-import communities per tenant. A
  catch-all vrf-export that tags the default also leaks the 0/0 into every
  importing VRF; add a `no-default` term ahead of it.
- Cross-fabric E-W: a flow's two legs decap on the primary node of each fabric.
  If different nodes, the reverse wing fails (`First path nsp2 install failed`).
  VRF pairs that must talk across fabrics must share the same primary node.
- Cisco vPC with `advertise-pip` / `advertise virtual-rmac`: Type-5 next-hops move
  to the PIP while hosts still source VXLAN from the VIP, and the SRX drops it as
  `Self but not interested`. The article's build leaves those knobs off.
- Failover: the same shared VTEP lets the survivor decap the orphaned fabric. The
  article's test cost roughly one dropped ping on a node failure.

## Verification

```
show chassis high-availability services-redundancy-group <n>
show chassis high-availability services-redundancy-group <n> monitor-object <name>
show route <vtep-ip> extensive            # both paths active under multipath
show route forwarding-table destination <vtep-ip>   # composite (ulst) next hop
show route table bgp.evpn.0 / show route receive-protocol bgp <leaf-vtep> table bgp.evpn.0
show route advertising-protocol bgp <upstream> <prefix> extensive
show security zones                        # Vrfs bound: 1 per tenant zone
show security flow session tunnel
show security flow session source-prefix <a> destination-prefix <b>
show security packet-drop records
```

## Lab validation

Commit-checked on vSRX 26.2R1.7, 2026-12-18 (`bench-vsrx-inet`, commit check
only, never committed). The vSRX is not an EVPN fabric or MNHA node, so this
checks syntax only.

- Loaded without syntax error: `security zones security-zone <z> vrf <vrf>`;
  `instance-type vrf` with `static route 0.0.0.0/0 next-table inet.0`,
  `vrf-table-label`, `protocols evpn ip-prefix-routes advertise direct-nexthop /
  encapsulation vxlan / vni`; rib-group with `import-rib` and `import-policy`;
  `auto-export family inet unicast rib-group`; `aggregate route ... as-path origin
  igp`; `security flow l4-key-ecmp` and `allow-reverse-ecmp`; `bgp group ...
  multipath` and `hold-time`; `load-balance per-packet` forwarding-table export.
  The one commit-check error was `Route-distinguisher must be configured for vrf
  instance`, because the RD line was omitted from that run.
- Not run (tool catalog rejected the paths before reaching the device): RD,
  `vrf-target`, prefix-list members, `condition ... if-route-exists`,
  `route-filter ... exact`, `then metric`, and the SRG/signal-route lines.
  [unverified]
- [unverified]: all runtime behaviour, failover timings, EVPN route exchange with
  NX-OS or Junos leaves, NX-OS syntax, and Junos 25.4 versus pre-25.4 zone
  behaviour (the vSRX is 26.2).
