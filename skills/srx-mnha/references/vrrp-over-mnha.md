# VRRP over MNHA (L2 first-hop redundancy without chassis cluster)

Independently written notes. Source: Karel Hendrych, "SRX Multi-Node High
Availability (MNHA) with VRRP", HPE TechPost, 2026-05-27,
<https://techpost.hpe.com/articles/srx-mnha-vrrp/article/>. Verify every
release and scale claim against current Juniper documentation before
production use.

## When to use it

- The article states the SRX4700 and the emerging SRX400 series do not support
  traditional chassis cluster, so VRRP is offered as an alternative way to
  provide an L2 first-hop VIP on those platforms. It "may be applicable in
  certain scenarios"; it is not a general replacement for native MNHA VIPs.
- Native MNHA L2 VIPs (switching or hybrid mode) have constraints the article
  lists as of Junos 25.4R1, see "Constraints by release". VRRP sidesteps them:
  several IP aliases per interface and IPv4 plus IPv6 on one unit (the article's
  lab runs 24.4R2-S3.5).
- Prefer native MNHA VIPs when their constraints do not bite; VRRP adds a second
  state machine to operate and test.

## Design

- Two independent state machines: MNHA (SRG1) and Junos VRRP.
- SRG1 runs `deployment-type routing`. Routing mode exposes `active-signal-route`
  and `backup-signal-route` and does not force native MNHA VIPs at commit time
  (hybrid mode also provides signal routes but requires native VIPs, which this
  design does not want).
- Signal routes are installed in the routing instance that hosts the ICL and ICD
  links, otherwise in inet.0.
- VRRP `track route` follows the active-signal route in that instance. The
  priority cost must be lower than the VRRP priority: a node without the route is
  then a VRRP backup at reduced priority. If the cost were equal or higher the
  group would go idle rather than backup.
- VRRP mastership therefore follows the SRG1 active node on administrative and
  monitor-object failover.
- The activeness probe (split-brain detection) sources from the VRRP VIP, so only
  the VRRP master can probe. If only the ICL fails, the backup cannot probe and
  correctly stays backup.
- Enable VRRP as a host-inbound protocol in every zone holding a VRRP interface;
  otherwise advertisements are dropped and both nodes become master.

## Annotated skeleton (placeholders)

```
# --- MNHA, SRG1 in routing mode; ICL/ICD in routing-instance <ha-ri> ---
set chassis high-availability services-redundancy-group 1 deployment-type routing
set chassis high-availability services-redundancy-group 1 peer-id <peer-id>
set chassis high-availability services-redundancy-group 1 active-signal-route <active-signal-ip>
set chassis high-availability services-redundancy-group 1 active-signal-route routing-instance <ha-ri>
set chassis high-availability services-redundancy-group 1 backup-signal-route <backup-signal-ip>
set chassis high-availability services-redundancy-group 1 backup-signal-route routing-instance <ha-ri>
# Probe sourced from the VRRP VIP (master only); dest is an upstream device
set chassis high-availability services-redundancy-group 1 activeness-probe dest-ip <probe-dest> src-ip <vrrp-vip>
set chassis high-availability services-redundancy-group 1 activeness-probe dest-ip routing-instance <client-ri>
# Higher value wins the boot-time tiebreak; give the peer a lower value
set chassis high-availability services-redundancy-group 1 activeness-priority <200-on-node1>

# --- VRRP ---
set protocols vrrp version-3                      # IPv6 and sub-second advertisements
set interfaces <ifd> unit <u> family inet address <node-ip>/<len> vrrp-group <g> virtual-address <vip>
set interfaces <ifd> unit <u> family inet address <node-ip>/<len> vrrp-group <g> priority 150
set interfaces <ifd> unit <u> family inet address <node-ip>/<len> vrrp-group <g> fast-interval 200
set interfaces <ifd> unit <u> family inet address <node-ip>/<len> vrrp-group <g> accept-data
# cost (100) < priority (150): node without the active-signal route drops to 50
set interfaces <ifd> unit <u> family inet address <node-ip>/<len> vrrp-group <g> track route <active-signal-ip>/32 routing-instance <ha-ri> priority-cost 100
# IPv6: same, using vrrp-inet6-group / virtual-inet6-address
# Multiple VIPs in one prefix: add more virtual-address lines AND no-accept-data
#   (node then does not answer ping or terminate VPN on the VIPs); or use a
#   second VRRP group for the extra IPs
set security zones security-zone <zone> host-inbound-traffic protocols vrrp
```

The article puts the common VRRP lines in a Junos group with wildcards
(`groups vrrp-1 interfaces <ifd> unit <*> ...`) and applies it with
`apply-groups`; each node keeps its own interface address and the VIP is shared.
Give each node a distinct interface address (article: .11 and .12 with VIP .10).

Commit-checked on vSRX 26.2R1.7, 2026-12-18 (`lab-vsrx-1`, commit check
only, never committed):

- VALID: `protocols vrrp version-3`; dual-stack `vrrp-group` /
  `vrrp-inet6-group` with `priority`, `fast-interval`, `accept-data`,
  `track route <ip>/32 routing-instance <ri> priority-cost 100`; zone with
  `host-inbound-traffic protocols vrrp`.
- NOT RUN to completion: the `chassis high-availability` SRG1 lines above. The
  MCP tool rejected `peer-id`, `active-signal-route` and `backup-signal-route`
  as "not in the junos-es 26.2 API catalog" before reaching the device (the
  vSRX is not an MNHA node). [unverified] on a device.
- [unverified]: behaviour of the whole design (no MNHA pair was available).

## Constraints by release

As stated in the article (verify against Juniper release notes):

- Junos 25.4R1, native MNHA L2 VIPs in switching and hybrid mode: one IPv4 OR
  one IPv6 VIP per logical interface. Dual-stack (IPv4 and IPv6) is planned for
  Junos 26.2R1 (a plan in the article, not a confirmed delivery).
- Multiple IP aliases (same or different prefixes in one VLAN) are a problem for
  native VIPs; proxy ARP/NDP responses come from each node's interface MAC.
- MNHA VIPs cannot overlap, even across SRGs with interfaces in different
  virtual routers.
- Junos 25.2R1-S1: maximum VIP scale per SRG raised from 32 to 2,000 for MNHA
  switching and hybrid mode.
- MNHA 3- and 4-node formations support only the L3 mechanism. The article says
  VRRP could hypothetically cover L2 there, without signal-route mastership
  steering as of 25.4R1. Not validated.
- Scale: the article observed SRX1600/4120/4300 reaching the upper hundreds of
  VRRP VIPs with default timers, and gives no platform qualification. Test your
  VIP count and timers on your hardware. Lab used Junos 24.4R2-S3.5 on SRX1600.

## Verification

```
show chassis high-availability information detail
show chassis high-availability services-redundancy-group 1
show vrrp summary
show vrrp detail
show log messages | match jsrp
show log messages | match vrrp
```

Expect: SRG1 ACTIVE node holds every VRRP group as master (`State: master`); the
BACKUP node shows `State: backup`; priorities match the SRG state; the active
signal route is present on the active node in `<ha-ri>`.

## Failover test (changes which node forwards traffic)

Not part of verification. Run it only with separate approval, in a maintenance window, after
both nodes pass the checks above:

```
request chassis high-availability failover services-redundancy-group 1 peer-id <peer-id>
```

## Failover behaviour (article's lab; not guarantees)

- Administrative SRG1 failover: about four lost packets at 1000 pps (same-switch
  lab). Logs show `JSRPD_HA_SRG_STATE_CHANGE` then `VRRPD_NEW_MASTER`.
- Sudden active-node loss (PFE killed): 828-913 ms loss, roughly three missed
  200 ms VRRP advertisements. VRRP moves first; MNHA waits for ICL BFD (3 x 1000
  ms) and the activeness probe before going ACTIVE (more than 7 s without
  `process-packet-on-backup`).
- IPsec on the VIP: `process-packet-on-backup` lets the backup process VPN
  packets before becoming ACTIVE and shortens failover; see the IPsec notes in
  `mnha-advanced-workflows.md`. IKE must be allowed on the VRRP interface zone.
- Aggressive VRRP fast-interval (200 ms) can interact with LACP timers: if the
  advertising member of an aggregate fails while others stay up, the backup may
  briefly become master.
- Interface-style source NAT to a VRRP address works; outgoing frames use the
  node MAC and replies use the VRRP MAC, so proxy-ARP-like behaviour is only
  partly mimicked by VIP aliases or a route to the pool via the VIP.
- Check that ICL/ICD BFD timers are slower than the underlay BFD so the HA links
  survive underlay convergence (article: 3 x 1000 ms versus 3 x 500 ms).
