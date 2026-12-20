# Host Tuning: CPU, Memory and Libvirt Shape

## Contents

- [Three layouts from the sources](#three-layouts-from-the-sources)
- [Kernel parameters](#kernel-parameters)
- [Libvirt domain shape](#libvirt-domain-shape)
- [Host services](#host-services)
- [Approval and rollback](#approval-and-rollback)

All values are the author's lab choices. Re-derive core numbers from your own
`lscpu -e`; do not copy them.

## Three layouts from the sources

| Platform | Host cores | RE | PFE | Memory |
|---|---|---|---|---|
| Mini-PC, i3 2C/4T | Core 0 and its sibling: OS, NIC IRQs, bridge | vSRX vCPU 0 | One isolated core plus sibling excluded from the scheduler; vCPU 1 pinned to host CPU1 | 2 vCPU, 4 GiB, 8 x 1 GB hugepages on a 16 GB host |
| Rugged, Atom 4C no SMT | Core 0 | 2nd and 3rd cores (host CPU1 and CPU2) | 4th core (host CPU3); the article says 1 RE core and 2 PFE cores is an option | 3 vCPU, 5 GiB, 8 x 1 GB hugepages on a 16 GB host |
| HPE DL110 40C/80T | Lower cores for host and IRQs | 2 cores set explicitly | 4, 8, 16 or 30 flow threads on the upper cores; sibling threads for 8C+8T and 15C+15T | 64 vCPU, 112 GB, 112 x 1 GB hugepages |

Newer CPUs may tolerate flow threads spread across cores and their siblings
(source note); test rather than assume.

## Kernel parameters

Placed on the bootloader command line (Debian `/etc/default/grub` plus
`update-grub`), effective next boot. What each did in the sources:

- `isolcpus`: remove the vSRX cores from scheduling and balancing.
- `nohz_full` (mini-PC) or `rcu_nocbs` (rugged, server): cut kernel noise on
  those cores. `nohz_full` is not built into every kernel; `dmesg` says when
  it is unsupported.
- `irqaffinity`: default IRQ affinity to the housekeeping cores.
- `default_hugepagesz=1GB hugepagesz=1G hugepages=<n>` and
  `transparent_hugepage=never`: reserved memory for the DPDK PFE. Guest
  memory must be at or below the pool.
- `mitigations=off`: all three articles. The server article states the
  assumption that one administrator runs both host and firewall and the
  environment is not multi-tenant. It is a security trade-off the owner must
  accept; the mini-PC article tells concerned readers to keep mitigations on
  with current kernel and microcode.
- Server only: `intel_iommu=on iommu=pt` for SR-IOV, plus `apparmor=0`,
  `audit=0`, `nosoftlockup`, `nmi_watchdog=0`. Those relax host security and
  monitoring; apply them only with owner approval.
- Rugged only: console on serial and `ipv6.disable=1`.

Check `/proc/interrupts` before and after: NIC queue interrupts should land
only on the housekeeping cores.

Filesystem: the sources mount SSD volumes with `noatime,nodiratime,discard`
and minimise swapping (`vm.swappiness=1`) to spare the SSD. LVM leaves free
space for snapshots; Btrfs is mentioned for reflink copies and checksums.

## Libvirt domain shape

Described, not reproduced (full XML is in the articles):

- `type=kvm`, 1 GB hugepage memory backing with `nosharepages`, `locked`
  and immediate allocation.
- Static vCPU count with a `vcpupin` per vCPU; the server flavour also pins
  `emulatorpin` to a housekeeping core.
- CPU mode `host-model` on the small boxes; `host-passthrough` with
  migration off on the server.
- A virtio disk holding the vSRX qcow2, a serial console, VNC bound to
  localhost, a virtio RNG.
- NICs in fixed order (management first). Bridge-type virtio interfaces on the
  small boxes; `hostdev` PCI entries with the vfio driver for each SR-IOV VF
  on the server.
- Autostart so the VM comes back with the host; use the libvirt edit command
  for later changes.

## Host services

The mini-PC article lists a small package set: KVM and libvirt, a time
service, `nftables`, `smartmontools`, `thermald`, an entropy daemon,
unattended upgrades, a mail relay for host reports, and capture tools. It
also advises SSH key login only, no desktop environment, and a login banner
reminding the operator about any non-systematic startup tweaks.

A startup job (the sources use cron `@reboot`; a systemd unit is the
systematic alternative) must: set the CPU governor or turbo policy, disable
IPv6 except where intended, lower swappiness, create VFs and set VF MACs on
the server, and start the VM with retries until it comes up. Write it for your
site; do not paste the author's.

## Approval and rollback

Kernel line, hugepages, bridge, VF and VM changes follow the approval table in
`SKILL.md`. Before the first reboot, copy the old bootloader configuration,
confirm console access, and note the exact previous kernel line.
