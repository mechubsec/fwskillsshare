# Rugged and Edge Build: Watchdog, Redeploy, Modem, Host Firewall

## Contents

- [Platform](#platform)
- [Storage resilience](#storage-resilience)
- [Modem as a next-hop router](#modem-as-a-next-hop-router)
- [Recovery job: what it must do](#recovery-job-what-it-must-do)
- [Redeploy flow: what it must do](#redeploy-flow-what-it-must-do)
- [Risks and safeguards](#risks-and-safeguards)
- [Host firewall](#host-firewall)
- [Junos side](#junos-side)

Source: "Industrial SRX mk1 (Project Taco)", Karel Hendrych, 2025-05-22, with
the host-firewall and bridge material from his 2024 mini-PC article. The
sources ship shell scripts. **This skill does not**; below is what such
scripts must do so you can write and test your own.

## Platform

Fanless, DIN-mountable, DC-powered industrial PC: 4-core Atom x7433RE with
in-band ECC, 16 GB RAM, NVMe, four I210 and one I226 Ethernet ports, an M.2
Quectel 4G/5G modem. Debian 12. Port roles: one WAN bridge, one management
bridge (host IP and vSRX `fxp0`), one trunk bridge to a switch, one modem
bridge. A DIN-rail PoE switch supplies the Layer 2 features the vSRX lacks.

## Storage resilience

Create an LVM logical volume and format it Btrfs with data and metadata in
`dup` mode, so every block is stored twice on one drive and a checksum error is
repaired from the copy. It halves usable space and does not replace a second
disk or backups.

## Modem as a next-hop router

- Put the modem in a mode where it presents a USB Ethernet interface with its
  own DHCP and NAT, so the vSRX treats it as a next-hop router.
- Give the interface a stable name with a link rule matching the driver, since
  the device name changes across reboots.
- The startup job sets the APN (default or read from the saved rescue config),
  switches the modem mode and resets it in a loop until the interface appears,
  brings it up, and enslaves it to the modem bridge.
- On the vSRX the modem-facing interface takes DHCP in a **separate routing
  instance** with its own default route, so modem traffic never mixes with the
  WAN instance.
- Intended use: one IPsec tunnel over WAN and one over the modem, BGP with BFD
  inside, failing over to the modem on WAN loss.
- Wireless or cellular bridges expose the platform to the carrier network; the
  vSRX should treat that zone as untrusted.

## Recovery job: what it must do

Run from cron every 10 minutes; each run must finish well inside 10 minutes.

1. Over SSH to the vSRX `fxp0` address (up to 5 tries, 40 s apart, connect
   timeout 20 s), fetch the rescue configuration.
2. Never delete a stored host copy. A failed or empty fetch is an error, not
   "no rescue config": log it and keep what is stored. If the vSRX positively
   reports no rescue config, alert and still keep the copy. If the fetch is
   complete and differs, store it as a new version, keeping earlier ones.
   (The source deletes the host copy in the absent case; do not copy that.)
3. Check `show chassis fpc pic-status` for an Online PIC. If not online, repeat
   up to 5 times, 30 s apart.
4. Trigger redeploy when SSH keeps failing or the PIC stays offline.
5. Log every decision to the system log.

## Redeploy flow: what it must do

1. Raise the CPU clock to speed boot (turbo on).
2. Destroy the VM and delete its disk and old init ISO.
3. Choose the newest saved rescue config that passed the check, else a default one; write it as the file the
   vSRX reads from an attached CD image, and build that ISO.
4. Copy a pristine Junos qcow2 (default named in a small text file, or passed
   in to start over with a different release) over the VM disk, start the VM.
5. Wait about four minutes, then restart the VM once from the host, because the
   second RE core is not allocated on first boot.
6. After a delay, turn turbo back off.
7. The new VM has a new SSH host key: remove the old known-hosts entry, but do
   not accept the replacement over the network. Set the disable flag (see
   safeguards) and alert. The operator reads the new key's fingerprint over the
   VM serial console, adds the matching key and clears the flag. A changed or
   unknown host key is never a reason to redeploy again, and never a reason to
   turn off host key checking.

## Access between the vSRX and the host

The recovery job pulls from the vSRX, so the vSRX needs no login on the host.
Prefer that. Configuration archival on commit pushes the other way and does need
one. If the operator wants it:

- Use a dedicated unprivileged account that only receives files into one
  directory, never root or an administrator account.
- In its `authorized_keys` entry use `restrict`, `from="<vSRX-mgmt-address>"`
  and a forced `command=` that permits only the upload. The command depends on
  whether the release uploads with SCP or SFTP, so test it.
- After a redeploy, replace the old public key instead of adding another.
- Treat what arrives as untrusted input. The recovery job restores only files it
  fetched and checked itself, never from the upload directory.

## Risks and safeguards

The recovery job destroys a VM. The source relies on the host staying healthy,
`fxp0` being reachable from the host, and a good saved rescue config. Add:

- Operator approval to install it, and a documented switch to disable it
  (for example, a flag file the job checks) before any maintenance window,
  upgrade, `commit confirmed` rollback wait or planned reboot of the vSRX.
- Never redeploy on a single failed check; keep the retry counts, and add a
  cap on redeploys per day so a boot loop does not run forever.
- Keep a copy of the replaced disk until the new VM is verified.
- Check a fetched config before storing it (not empty, has the expected top-level
  sections and no error text), and keep several versions.
- The rescue config only holds what you saved with `request system
  configuration rescue save`; remind the operator on the login announcement.
  Configuration committed but never rescue-saved is lost on redeploy.
- Keep secrets out of the host copy where possible: a rescue config can hold
  password hashes and keys, so protect the file (mode 600) and the host.
- Test on a spare VM first, and test both failure paths (no SSH, PFE offline).

## Host firewall

The nftables set the sources describe, in words: flush and rebuild; accept
established and related, drop invalid; rate-limit ICMP and ICMPv6; allow new
SSH only from named management sets (IPv4 and IPv6) and log it; allow NTP from
the management subnet; accept loopback; reject the rest with a rate limit;
forward policy drop. Output is allowed, which the author calls sub-par. Check
the file with `nft -c`, reload, and list the ruleset; keep a console while
doing so.

## Junos side

Day-1 elements shown in the Taco sample (commit-checked where noted in
`vsrx-commit-check-2026-12-19.md`): descriptions naming the adjacent bridge and
NIC, VLAN units on a trunk interface, a management `fxp0` address, a WAN
routing instance, a modem routing instance with a DHCP interface, source NAT
for trust and management to WAN, a default log-and-deny global policy, SSH
hardening (key login, a restricted cipher list, rate limit), configuration
archival on commit to the host (optional, see the access section above), and a login announcement reminding the operator
to save the rescue configuration.
