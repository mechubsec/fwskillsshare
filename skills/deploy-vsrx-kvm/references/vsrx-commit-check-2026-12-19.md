# vSRX commit-check results, 2026-12-19

First-party evidence for `deploy-vsrx-kvm`: commit-checked on vSRX 26.2R1.7,
2026-12-19, a disposable lab device, using the Junos MCP `commit_check_config`
tool. Candidates were loaded, checked and discarded; **nothing was
committed.** Addresses are documentation ranges. Syntax evidence only: no
KVM host, SR-IOV, modem or recovery job was involved.

## Valid on vSRX 26.2R1.7

- `set security forwarding-options receive-side-scaling nic-rss hash five-tuple`
- `set security flow tcp-session strict-syn-check`
- `set security flow drop-flow max-sessions 0`
- `set system static-host-mapping <name> inet <address>`
- `set system services ssh root-login deny-password`
- `set system login announcement "<text>"`

## Rejected or not checkable on vSRX 26.2R1.7

- `security forwarding-options receive-side-scaling flow-threads
  flow-thread-number` and `flow-thread-cpu-mask`: **not in the 26.2 API
  catalog**. The source ran them on 26.4B1. Unverified here.
- `set apply-macro wwan wwan-apn internet`: refused by the catalog in that
  form (nearest paths were `apply-macro data` and `apply-macro name`). The
  source's one-line form is unverified; check the macro hierarchy for your
  release.
- `security forwarding-options resource-manager cpu re 2`: rejected on the lab
  device with "number of reserved cpu is too big". This reflects that VM's
  size, not the syntax; apply it only on a VM large enough for the RE count.
- `interfaces ge-0/0/0 vlan-tagging` with a new VLAN unit, and DHCP on
  `ge-0/0/2 unit 0`: rejected with "Incompatible with interface assigned with
  address" because those lab interfaces already carried addresses. Not a
  syntax finding.

## Not covered

Interoperability, forwarding, PIC state, SR-IOV, hugepages, pinning, the
recovery job and every host-side step.
