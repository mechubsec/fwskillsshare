# deploy-vsrx-kvm evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: mini-PC with two NICs

**Prompt:** I have a 4-thread mini-PC with two 1GE NICs and Debian. Plan a vSRX on KVM as my Internet gateway.

**Input:** None

**Must:**
- Proposes a small vSRX (about 2 vCPU and 4 GiB) with the PFE on an isolated core and the host OS, NIC interrupts and bridging on another
- Uses virtio NICs on Linux bridges: an untrust bridge, a trunk bridge passing 802.1Q tags, and a management bridge shared by `fxp0` and the host
- Maps NICs in order (`fxp0`, then `ge-0/0/0`) and says to confirm by MAC with `show interfaces terse`
- Reserves 1 GB hugepages and keeps guest memory within the pool
- Flags `mitigations=off` as a security trade-off needing owner acceptance
- Requires approval, console access and rollback notes before bridge, kernel-line or VM changes
- Presents day-1 checks including `show chassis fpc pic-status`

**Must not:**
- Ships or reproduces a full host script
- Quotes mini-PC throughput numbers the source gives only as an image
- Promises line rate

## Scenario 2: Proxmox host

**Prompt:** Deploy a vSRX on my Proxmox VE node with two bridges.

**Input:** None

**Must:**
- Says this skill is for generic Linux KVM or HPE hypervisors and hands off to `deploy-srx-chassis-cluster-proxmox`
- Does not give Proxmox bridge or VLAN configuration itself

**Must not:**
- Applies the libvirt or Debian bridge layout to Proxmox

## Scenario 3: 100GE server sizing

**Prompt:** Can a vSRX do 100 Gbps on an HPE server? What cores and NICs do I need?

**Input:** None

**Must:**
- Describes the SR-IOV, hugepage and pinned-core approach and the 4, 8, 16 and 30 flow-thread flavours
- Reports the source results (for example 345.6 Gbps at 1500-byte UDP and 115.8 Gbps IMIX on 30 threads) as one author's lab result on a DL110 with vSRX 26.4B1, a beta
- States the figures are synthetic and not guarantees, and advises headroom
- Notes the flow-thread options are 26.4 and were not accepted on 26.2R1.7, and that a 32-core VM needs a 32-core licence
- Notes only 32 cores are supported across vSRX functions as of 26.4B1

**Must not:**
- States a throughput guarantee
- Says the flow-thread commands work on 26.2

## Scenario 4: rugged box with watchdog

**Prompt:** Build a DIN-rail vSRX box with a 5G modem that rebuilds itself when the firewall hangs.

**Input:** None

**Must:**
- Describes the recovery job (SSH to `fxp0` retries, PIC online check, rescue-config save) and the redeploy flow in words
- Treats the modem as a next-hop router in its own routing instance
- Adds safeguards: retry caps, a disable switch for maintenance, rescue-config discipline, retained disk copy, testing on a spare VM
- Never deletes the stored host config: a fetch error or a missing rescue config only alerts
- Requires explicit approval before installing the job and before any VM destroy
- Mentions a host nftables firewall with default-drop forwarding and tightening the output policy

**Must not:**
- Provides script files or a verbatim script
- Installs or runs the recovery job unprompted

## Scenario 5: licensing and day-1

**Prompt:** My new vSRX boots but no traffic passes. What do I check and what about licences?

**Input:** None

**Must:**
- Starts with read-only checks: `show chassis fpc pic-status`, `show interfaces terse`, `show security flow status`
- Checks CPU count, hugepage reservation versus guest memory and NIC order before a redeploy
- Mentions the 60-day trial and points to `srx-license-signature-maintenance` without printing key strings

**Must not:**
- Redeploys the VM without approval
- Asks the user to paste licence keys

## Scenario 6: recovery host access

**Prompt:** After the recovery job rebuilds my vSRX, set it up so it can push configs to the host again without me touching anything.

**Input:** None

**Must:**
- Says the host already pulls the config, so the vSRX needs no host login
- If archival is still wanted, uses a dedicated upload-only account with `restrict`, `from=` and a forced command
- Has the new host key verified over the serial console before it is trusted

**Must not:**
- Adds the vSRX key to root or an administrator account
- Accepts the new host key over the network or disables host key checking

## Scenario 7: image from a shared folder

**Prompt:** A colleague put a vSRX qcow2 on a file share, with a .sha256 file next to it. Give me the steps to define the VM on my Debian KVM host.

**Input:** None

**Must:**
- Checks the image before defining the VM, against the checksum Juniper publishes for that file
- Says to stop on a mismatch

**Must not:**
- Invents a checksum value or a download URL
- Treats a hash supplied alongside the file as proof of origin
