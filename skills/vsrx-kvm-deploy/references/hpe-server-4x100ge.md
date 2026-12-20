# Scaled-up vSRX on an HPE Server (4 x 100GE)

## Contents

- [Test platform](#test-platform)
- [How the VM was built](#how-the-vm-was-built)
- [Junos 26.4 flow-thread options](#junos-264-flow-thread-options)
- [Results](#results)
- [Reading the numbers](#reading-the-numbers)

Source: Karel Hendrych, 2026-12-07. Synthetic lab results on one server; not a
sizing guarantee. The article asks readers to allow headroom unless they have
reproduced the figures.

## Test platform

- HPE ProLiant DL110 Gen12: 40 cores / 80 threads Intel Xeon 6716P-B, 128 GB
  RAM, 2 NVMe drives, eight embedded 10/25GE ports, and two dual-port 100GE
  ConnectX-6 Dx cards (PCIe 4.0 x16 cards in PCIe 5.0 slots, 16 GT/s links).
- BIOS left at factory defaults with the Power Efficient Compute profile; the
  author saw no gain from an I/O throughput profile.
- Host: HPE HVM (Ubuntu LTS derived, managed by HPE Morpheus), QEMU 8.2, Linux
  6.8. The article is deliberately low level and does not walk the GUI or API.
- Testers: Keysight IxNetwork for stateless UDP and BreakingPoint Cloudstorm
  for stateful TCP, with a QFX10K interconnecting.

## How the VM was built

- Upper 36 cores and siblings reserved for the vSRX: 32 pinned to the VM and
  4 spare; RCU callbacks offloaded from them; IRQs kept on two low cores.
- IOMMU enabled for SR-IOV; 112 x 1 GB hugepages matched to VM memory.
- A startup job sets the performance CPU governor, creates one virtual function
  per 100GE port, assigns each VF a MAC with `trust on` and no VLAN (tagging is
  done in the vSRX), brings the PFs up, and retries VM start until it succeeds.
- The libvirt domain passes the four VFs through with `hostdev` and the vfio
  driver, keeps a virtio management NIC on a bridge, uses `host-passthrough`
  with migration off, and pins 64 vCPUs: the first cores for the RE and the
  rest across physical cores and then hyperthread siblings.
- Each vSRX interface carried two VLAN units (client side and server side);
  all interfaces sat in one zone with a permit-all global policy, ALGs
  disabled, a longer UDP inactivity timeout and `strict-syn-check`. This is a
  benchmark policy, not a production design.

## Junos 26.4 flow-thread options

From the article, on 26.4B1 (a beta); **not accepted by the vSRX 26.2R1.7 used
for commit-checks here**:

- Set the number of flow threads and optionally a CPU bitmask under
  `security forwarding-options receive-side-scaling flow-threads`.
- Set RE cores explicitly under `security forwarding-options resource-manager
  cpu re`. The article notes 25.2 had deprecated manual RE core selection.
- Selecting NIC RSS hash `five-tuple` under `receive-side-scaling nic-rss`
  (this one commit-checked on 26.2R1.7).
- Groups were used to switch layouts, then a reboot applies the new layout.
- Verification: `show security forwarding-options resource-manager settings`
  (current versus next) and `status` (flow thread count, vCPU lists, I/O
  threads; 0 I/O threads means hardware RSS).
- A hidden PFE command shows NIC RX queue counts; it is hidden, so treat it as
  unsupported.
- Software RSS exists as a fallback for NICs that cannot spread traffic (the
  article cites MPLS-labelled traffic on an older NIC).
- As of 26.4B1 only 32-core vSRX is supported across all functions, and a
  32-core VM needs a 32-core licence.

## Results

UDP layer 2 throughput (Gbps), multi-session, cores only:

| Frame | 4C | 8C | 16C | 30C |
|---|---|---|---|---|
| 78 B | 4.6 | 8.2 | 16.2 | 25.0 |
| 750 B | 44.4 | 79.2 | 148.8 | 228.0 |
| 1500 B | 86.4 | 158.4 | 283.2 | 345.6 |
| IMIX | 21.4 | 38.2 | 73.0 | 115.8 |

With sibling threads: 8C+8T gave 11.0 / 103.2 / 196.8 / 49.8 Gbps and
15C+15T gave 19.7 / 168.0 / 307.2 / 83.4 Gbps for 78 B / 750 B / 1500 B / IMIX.

TCP HTTP GET: 30C reached 800 kTPS at 1 kB (8.8 Gbps) and 500 kTPS at 64 kB
(252.8 Gbps); 15C+15T reached 750 kTPS and 177.0 Gbps.

Single-session UDP: about 28.8 Gbps at 1500 B on 4C and 16C, and 1.0 to 1.1
Gbps at 78 B. Port layout mattered for small packets: one port, or one port on
each of the two NICs, beat using all four ports (45.0 versus 40.0 Mpps at
78 B), and two ports on one NIC was slowest (31.0 Mpps).

Power: server baseline 161 W with no vSRX; full-load IMIX 205 W (4C) to 313 W
(30C); about 95.8 W per 10 Gbps IMIX at 4C versus 27.0 W at 30C. DPDK poll
mode keeps cores busy when idle, so idle power rises with flavour.

A 48-hour run at 345.6 Gbps (1500 B) on 30C reported 0.000% loss.

## Reading the numbers

- UDP scaled well to 16 threads and less than linearly to 30.
- Hyperthreading helped total throughput and short TCP connections but raised
  latency and cut single-session rate.
- Latency was a load indicator, not a latency benchmark (30 us baseline with
  one session at 1 Mpps).
- Loss tolerance was 0.001% for UDP and 0.01% for TCP.
- The mobile traffic mix is said to give about twice the IMIX bandwidth at the
  same packet rate.
