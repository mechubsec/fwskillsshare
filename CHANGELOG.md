# Changelog

## Unreleased

- **deploy-vsrx-kvm** (0.1.6), **deploy-csrx-proxmox** (0.1.9), **deploy-srx-chassis-cluster-proxmox** (1.2.11): check the vSRX or cSRX image against the published checksum before using it. Not tested on a device.

- **firewall-config-diff** (1.1.5): counts a difference when SRX and PAN-OS treat traffic within a zone differently by default.

- **parsing-fortinet-configs** (1.1.13): reads `srcaddr6`, `dstaddr6`, their negate settings and the IPv6 Internet Service matches. Not tested on a device.
- **firewall-config-conversion** (1.1.8): the ASA ACL and manual NAT examples now follow the destination-zone and `after-auto` rules.
- **firewall-config-conversion** (1.1.7): FortiOS output puts IPv6 addresses in `srcaddr6` and `dstaddr6`.

- **srx-initial-setup** (1.4.13): screen changes on the zone that carries management are a lockout risk; removed the statement that management traffic skips screens.
- **srx-remote-access-ikev2** (0.1.6): warns that the J-Web login may be served on the internet-facing interface and requires an outside test. Not tested on a device.

## 1.19.0 — Safer device steps, closer parsing and conversion

**New device steps in this release were not tested on a device.** This includes the new apply, confirm, undo, rollback and recovery steps. The one exception: the added IDP global policy and AutoVPN certificate lines passed a commit check on vSRX 26.2R1.7, with nothing committed. Try the steps on a lab device first.

- Contributing: a checklist for promoting a draft skill to v1.0.0.
- Records and examples use documentation addresses and placeholders, and `just lint` checks for private lab identifiers (`deploy-sd-onprem-proxmox` 1.2.11, `deploy-srx-chassis-cluster-proxmox` 1.2.10, `firewall-best-practices-audit` 1.5.5, `srx-syslog-logging` 1.1.10, `srx-dynamic-ip-feed` 1.1.8).
- `install.sh`: renamed or withdrawn skill folders are now moved to a backup instead of deleted; a local git checkout that is not a clean release is reported, and `--ref` is refused when the checkout cannot satisfy it.

- `srx-license-signature-maintenance`: corrected the shell-history advice, and added how to read install status and what rollback exists for AppID and IDP.

- `deploy-sd-onprem-proxmox`, `deploy-clearpass-proxmox`: check vendor images against the published checksum or signature before running or writing them.
- `srx-license-signature-maintenance`: record the offline bundle source and checksum, and recheck before and after each transfer.
- `ngfw-compliance`: added CMMC Level 2 POA&M eligibility limits and 3.13.7 split tunneling; added PCI DSS 1.4.3, 1.4.5, 10.5.1 and 10.6 rows with the log retention minimum.
- `srx-disa-stig-compliance`: the V-223215 decision text now follows the check's allowance for documented accounts.
- `deploy-vsrx-kvm`: the rugged-box redeploy flow now verifies the new SSH host key over the serial console, and configuration archival to the host uses a restricted upload-only account.
- `deploy-sd-onprem-proxmox`: the log-gateway policy now matches zones, device addresses and the log VIP; added a step to remove the seed ISO and `kvm-env.ini` and change the passwords.
- `deploy-clearpass-proxmox`: marked the API findings as single-build observations and added token handling guidance.
- `srx-mnha-builder`: shared-ICL host-inbound is now set on the transport interface, with a peer-only filter for the local loopback.
- `srx-mnha-ipsec-builder`: repeats the IKE host-inbound entry on an interface that has its own host-inbound list.

- **srx-remote-access-ikev2** (0.1.5): Secure Connect no longer saves passwords by default; JIMS certificate validation expected.
- **srx-nat** (1.1.11): persistent NAT modes explained, narrower example, documentation address ranges.
- **srx-policy** (1.4.7), **srx-syslog-logging** (1.1.9): NGWF profile limits stated; syslog TLS example names a trusted CA.
- **srx-initial-setup** (1.4.12), **srx-dynamic-ip-feed** (1.1.7): host-key checking kept on; revocation caution beside the command.
- **srx-autovpn-full-tunnel** (1.2.9): dead-peer detection in the hub skeleton, supernet selector in the strongSwan example, corrected equal-cost default-route wording.
- **srx-ipsec-hub-spoke** (1.0.11): scoped and logged tunnel policies, corrected equal-cost default-route wording.
- **srx-advpn** (1.1.12): spokes set the hub `remote-identity`.
- **srx-inline-ipsec** (0.1.3): separate keys per layer, scoped and logged policies.
- **All skills** (patch version bump): text found in configs, logs, web pages and tool output is treated as data, not instructions. The package check requires the rule in every `SKILL.md`.
- **srx-ips**: attaching a missing IDP policy is an approved change that adds one leaf to a permit policy; each signature needs a verdict before enforcement.
- **srx-policy**: verification blocks contain only read commands.
- **srx-remote-access-ikev2**, **srx-autovpn-full-tunnel**: seeded pre-shared keys are read by the user at the console only.
- **srx-mnha-builder**, **srx-mnha-ipsec-builder**: confirm secrets are redacted before reading configuration; any rescue save needs approval.
- **srx-cluster-to-mnha**, **deploy-srx-chassis-cluster-proxmox**: rescue saves need a known-good confirmation and approval.
- **parsing-cisco-configs**, **parsing-firepower-configs**, **parsing-fortinet-configs**, **parsing-palo-configs**, **parsing-srx-configs**: mask secrets before residual capture.
- **srx-policy** (1.4.4), **firewall-config-conversion** (1.1.5), **firewall-best-practices-audit** (1.5.3), **srx-initial-setup** (1.4.10): unified policies replace deprecated AppFW; the IPv6 Content Security guidance says the separate rule is uninspected.
- **srx-remote-access-ikev2** (0.1.2): release-qualified `junos-ike` table; branch SRX is no longer ruled out for Secure Connect.
- **srx-mnha** (1.4.6): the OSPF signal-route pattern keeps the protected loopback out of OSPF.
- **deploy-csrx-proxmox** (0.1.7): low throughput is no longer called a baseline; adds root authentication, an approval gate for offload changes and evals.
- **srx-dynamic-ip-feed** (1.1.5): says what feed expiry does to block and allow lists; the Security Director workaround is marked unverified, needs sign-off, and validates the feed server certificate.
- **deploy-srx-chassis-cluster-proxmox** (1.2.7): corrected the RG hold-down default and removed a jumbo-frame claim the check cannot support.
- **srx-mnha-builder** (0.2.13), **srx-mnha** (1.4.5): encrypted-ICL verification uses the `ha-link-encryption` form.
- **srx-advpn** (1.1.10): per-spoke static gateways are described as static hub-and-spoke without shortcuts, not as an ADVPN fix.
- **srx-cluster-to-mnha** (1.0.8): a redundancy group with a routed uplink and gateway LANs becomes one hybrid SRG; the worked example now includes the ICL zone and encryption it claims.
- **deploy-vsrx-kvm** (0.1.3): the recovery job never deletes the stored host configuration.
- **Confirming a pending commit** (srx-mnha-builder 0.2.12, srx-ips 0.1.12, srx-mnha-ipsec-builder 0.1.10, srx-syslog-logging 1.1.7, and the shared apply steps): use `confirm_commit` or `confirm_junos_change_set`, never a re-sent config; corrected how the server is identified.
- **Undo files** (srx-mnha-builder, srx-mnha-ipsec-builder): restore changed values, and test an undo after its stage, not before.
- **Impact warnings** (srx-advpn 1.1.9, srx-ipsec-hub-spoke 1.0.9, srx-autovpn-full-tunnel 1.2.6, srx-mnha 1.4.4, srx-mpls-in-flow 1.0.11): SA clears, restarts, the VRRP failover test, `peers-synchronize` and packet mode now state what they affect.
- **deploy-srx-chassis-cluster-proxmox** (1.2.6): change the per-NIC firewall flag on cluster NICs only and keep the rule file.
- **deploy-sd-onprem-proxmox** (1.2.7): device removal needs approval and a 403 is a stop; log the shadowing policy instead of deleting it.
- **Apply steps** (srx-advpn 1.1.8, srx-ipsec-hub-spoke 1.0.8, srx-autovpn-full-tunnel 1.2.5, srx-nat 1.1.9, srx-mnha 1.4.3, srx-mpls-in-flow 1.0.10, srx-dynamic-ip-feed 1.1.4): a shared confirmed-commit procedure, with what it does not cover; VPN skills move spoke routes into the tunnel last.
- **deploy-srx-chassis-cluster-proxmox** (1.2.5): approval per phase, snapshot and host backup, a confirmed commit for cluster configuration, and a rollback section.
- **srx-syslog-logging** (1.1.6): the management-instance note warns about lockout.
- **deploy-sd-onprem-proxmox** (1.2.6): the `management-instance` note says how to keep management access.
- **srx-mnha-ipsec-builder** (0.1.9): without confirmed commit on the server, the user applies Phase A at the CLI.
- **firewall-config-diff** (1.1.3): a reorder that changes what happens to traffic is counted; a PAN-OS App-ID or other application match paired with a port match is a change; inspection on one side only is a change; anything affecting traffic that could not be compared gives `INCONCLUSIVE`, not `EQUIVALENT`.
- **firewall-best-practices-audit** (1.5.2): remediation snippets edit the rule in place and remove `any`, warn before changes that can cut off access, remove only exact duplicates, and disable SNMP communities on FortiGate. The worked example is one ordered block with the deny last. DH groups 22-24 count as weak.
- **srx-initial-setup** (1.4.9): the `untrust` host-inbound check reads zone and interface level and keeps `dhcp` on DHCP clients; the management example no longer uses a WAN port; `configured` means no open gaps, with a new gap for permit-any policies; root is verified on the console, with a root SSH login gap; IPv6 screen statements are under `ip`.
- **firewall-config-conversion** (1.1.4): one rule for every target against matching more than the source (users, URL categories, applications, schedules, negation, monitor-only rules). The ASA emitter keeps the destination zone, PAN-OS output sets the intrazone default, FortiGate NAT no longer adds a policy, and the ASA NAT section and SRX disabled-rule forms are corrected.
- **parsing-firepower-configs** (0.2.10): marks `MONITOR` rules as non-terminal.
- **parsing-srx-configs** (1.4.6): takes zones from global policies and marks them, reads excluded addresses and per-interface host-inbound settings.
- **parsing-palo-configs** (1.1.10): reads the security rule type (`intrazone`, `interzone`).
- **parsing-firepower-configs** (0.2.9): extracts users, URL categories, time ranges and dynamic objects from access rules. The FMC field names are not verified.
- **parsing-cisco-configs** (1.1.10): shared schema adds `_global` and `interface_host_inbound`.
- **parsing-fortinet-configs** (1.1.10): shared schema update.
- **parsing-checkpoint-configs** (0.1.3): shared schema update.
- **parsing-sonicwall-configs** (0.1.3): shared schema update.
- **parsing-opnsense-configs** (0.1.3): shared schema update.
- **firewall-best-practices-audit** (1.5.1): host-inbound checks evaluate per-interface settings; global policies with zones are handled as global.
- **firewall-config-diff** (1.1.2): compares per-interface host-inbound settings.
- **firewall-config-conversion** (1.1.3): handles per-interface host-inbound settings.
- **srx-ips** (0.1.11): the global policy example that attaches an IDP policy now includes the zone and address matches, and says that zones are `match from-zone` and `match to-zone`. Local models guessed `match source-zone`, which Junos does not have.
- **srx-autovpn-full-tunnel** (1.2.4): shows the IKE lines for certificate authentication, until now only in `srx-advpn`.
- The new lines in both skills passed a commit check on vSRX 26.2R1.7 (nothing committed).
- **parsing-srx-configs** (1.4.5): reads `security policies default-policy` instead of always appending a deny, and handles `apply-groups` by asking for `display inheritance` output or marking the parse incomplete.
- **parsing-fortinet-configs** (1.1.9): a policy with no `set action` line is a deny, the FortiOS default.
- **parsing-palo-configs** (1.1.9): reads overridden `intrazone-default` and `interzone-default` rules, and places Panorama shared post-rules after device-group post-rules.
- **parsing-firepower-configs** (0.2.8): maps every default-action value, and flags API pulls made without `expanded=true`. The value list is not verified against an on-prem FMC.
- **firewall-config-diff** (1.1.1): matches implicit default rules by zone and reports a different action as a change.
- **firewall-config-conversion** (1.1.2): reports a source default that differs from the target default as a manual item.
- **firewall-best-practices-audit** (1.5.0): new check `SEC-DEFAULT-PERMIT` for a default policy that permits.

## 1.18.1 — DNS and NTP with a management instance, standalone installer fix

- **srx-initial-setup** (1.4.8): on a device with `system management-instance`, DNS and NTP servers reached through the management port need `routing-instance mgmt_junos`. Without it, a plain `name-server` commits cleanly and names do not resolve. The stage reference now gives both forms and how to check them. Juniper's DNS guide says the option is not supported on SRX, while in the lab it worked on SRX1600, SRX440 and vSRX and failed on SRX345: the skill states both. The NTP form comes from Juniper's documentation and has not been tested on an SRX in the lab.
- **Installer**: `install.sh` run on its own, without a clone next to it, now finds the downloaded skills whatever the repository is called. In a copy of this repository under another name it always stopped with "no checksum manifest", before changing anything. Installing from a clone was not affected.

## 1.18.0 — Deployment skills renamed

- **Breaking, deployment skills renamed** to `deploy-<what>-<where>`, so they sort together and the name says what goes where. Only names, versions and cross-references changed, not the guidance:
  - `sd-onprem-proxmox-deploy` → `deploy-sd-onprem-proxmox` (1.2.5)
  - `clearpass-proxmox-deploy` → `deploy-clearpass-proxmox` (0.2.8)
  - `csrx-proxmox-deploy` → `deploy-csrx-proxmox` (0.1.6)
  - `vsrx-kvm-deploy` → `deploy-vsrx-kvm` (0.1.2)
  - `srx-chassis-cluster-proxmox` → `deploy-srx-chassis-cluster-proxmox` (1.2.4)

  **The old copies are deleted from existing installs on the next installer run**, after the renamed skill is in place if it was selected; otherwise the installer prints the command to install it. `--skill <old name>` fails naming the new one. Update prompts and scripts that use the old names.
- **srx-policy** (1.4.3), **srx-initial-setup** (1.4.7), **srx-cluster-to-mnha** (1.0.7), **srx-syslog-logging** (1.1.5): point to the new names.

## 1.17.0 — Check Point, SonicWall and OPNsense draft parsers; one compliance skill

The three new parsers are **untested drafts**: Check Point and SonicWall have never seen a real export, and OPNsense was checked against one lab firewall only. Review everything they produce. **Breaking:** the six compliance skills are now one; read the first entry before you run the installer again.

- **Breaking, ngfw-compliance** (1.0.0, new): one skill replaces `pci-ngfw-compliance`, `hipaa-ngfw-compliance`, `cmmc-nist-800-171-ngfw-compliance`, `cis-controls-ngfw-compliance`, `iso27001-ngfw-compliance` and `soc2-ngfw-compliance`, which are removed. The shared workflow, runtime intake, evidence rules and checks live in its `SKILL.md`; each framework's guide, control mapping, assessment workflow and sources load on demand from `references/<framework>/`, with repetition removed from the guides. New: a table of who assesses each framework and what a firewall configuration cannot show. Corrected wrong ISO and CIS control numbers and refreshed the CMMC and HIPAA status notes. **The six old skills are deleted from existing installs on the next installer run**, after the replacement is in place if it was selected; the installer now prints which skill replaces each removed one and the command to install it (unless it is installed in that run or already present), and `--skill <retired name>` fails naming the successor. The removed `srx-idp*` skills now name `srx-ips` the same way. `srx-disa-stig-compliance` (1.0.4) stays separate and now lists the new skill in `related_skills`. `--family compliance` installs two skills instead of seven.
- **Families**: `srx-chassis-cluster-proxmox` moved from `srx` to `deployment`, next to the other skills that build guests on a hypervisor. `--family srx` no longer installs it; `--family deployment` and `--all` do. Its name and content are unchanged, and installed copies stay.
- **parsing-checkpoint-configs** (0.1.2, new untested draft): Check Point R80+ management exports to the shared schema: ordered and inline layers, negated cells, VPN-only rules, automatic NAT, access roles and incomplete exports. Written from Check Point documentation and tested on synthetic exports only; no real export has been parsed.
- **parsing-sonicwall-configs** (0.1.2, new untested draft): SonicWall SonicOS 7 API JSON and CLI exports to the shared schema: per-zone-pair rule order, deny versus discard, built-in objects, NAT, and filters such as Geo-IP. `.exp` files are detected and not parsed. SonicOS 6.5 and 8 field shapes and Policy Mode are not covered. Written from SonicWall documentation and tested on synthetic exports only; no real export has been parsed.
- **parsing-opnsense-configs** (0.1.2, new untested draft): OPNsense `config.xml` and REST API JSON to the shared schema: legacy and new-style rules, quick versus last-match order, automatic rules, aliases, port forwards and outbound NAT. pfSense files are detected and refused. Written from the OPNsense 26.7.11 source and tested on synthetic configs; the only real check was read-only against one small lab firewall on 26.7.5, no production config. The shared schema accepts `opnsense` as a source vendor.
- **firewall-config-conversion** (1.1.1), **firewall-best-practices-audit** (1.4.0), **firewall-config-diff** (1.1.0): accept Check Point, SonicWall and OPNsense as sources, and route Firepower to its own parser. Conversion *to* the three new vendors is not supported.
- **Published servers**: the conversion, audit and diff skills now say whether each vendor matches a policy before or after destination NAT. SRX, ASA 8.3+ and OPNsense match the real server; PAN-OS and SonicWall the public address. Where that is not verified (Check Point, Firepower), conversion makes the rule a manual item and the diff is `INCONCLUSIVE`.
- **Shared schema**: policies and NAT rules gain `unexpressed_conditions`, a list of match conditions the schema has no field for, so a rule that is narrower than it looks says so. NAT rules gain `services` (the port matched before translation) and `disabled`; without them a port-443 forward read as forwarding every port. `dynamic_source.kind` gains `unresolved`, and `source_vendor` gains `opnsense`. The five parsing skills fill the new NAT fields, and the audit, diff and conversion skills use all of them: such a rule is never a deny-all, a duplicate or a shadowing rule, a wide-open allow is reported as heuristic with the condition quoted, and conversion emits it commented out as a manual item. The diff verdict can now be `INCONCLUSIVE`.
- **Parser corrections** found in the same review: ASA twice NAT lists the destination as mapped then real, and a server published on ASA or by FMC auto NAT is now recorded by the port clients connect to; FortiGate central SNAT `orig-port` is a source port; FMC `sourcePorts` no longer count as services.
- **Lab names**: skills, evals and test records name lab devices by role (`lab-vsrx-1`) instead of by their real hostnames. Patch bumps for the six skills involved; no guidance changed.

## 1.16.2 — Installer safety, agent-guided install and release checks

- **All 38 skills**: patch version bump. The unattended runtime-intake clause (#157) and the feed-precedence note in `srx-dynamic-ip-feed` (#159) had landed without one, so two different contents shared each version number.
- **srx-advpn** (1.1.7): the IKE policy used `certificate trusted-ca LAB-CA`, which Junos reads as a CA index and rejects (`Invalid numeric value`). It is now `trusted-ca ca-profile LAB-CA`, parsed by a commit check on vSRX 26.2R1.7 (nothing committed).
- **Agent-guided install** (#160): the README prompt links straight to the guide, and the guide gives exact commands for the latest tag and the checksum check, says how to find draft skills, and explains when existing skills are skipped.
- **Before you install**: removed the claim that two skills ship Python helpers. None do since 1.15.0.
- **Installer**: with no usable terminal, or after three invalid menu entries, it now stops and shows the selection flags; it used to install everything, or exit silently. Overwriting a skill copies the new version first and restores the old one if that fails, a symlinked skill is replaced without touching its target, and the download directory is removed on exit. `--list` shows each skill's version, marks drafts and describes each family.
- **CI**: a skill that changed since the last release without a version bump, a README version that disagrees with its `SKILL.md`, and a tree that cannot be published downstream now fail the required check. The installer tests also run in CI, and Dependabot updates the pinned actions weekly.
- **Publishing**: the downstream gate accepts the README link to `mechubsec/firewallintentconverter`.

## 1.16.1 — AutoVPN unnumbered st0 clarification

- **srx-autovpn-full-tunnel** (1.2.1): "unnumbered" `st0` means `family inet` with no address; `unnumbered-address` is a syntax error on `st0` (vSRX 26.2 commit check). A local model read the word as the statement.

## 1.16.0 — SRX TechPost skills: inline IPsec, remote access, SSE, vSRX on KVM

Four new draft skills and five skill updates, built from HPE TechPost articles and checked against a vSRX 26.2R1.7 by commit check only (nothing committed). The catalog grows from 34 to 38 skills. Article authors Karel Hendrych and Mark Barrett are credited with permission in a new *Source authors* section of CONTRIBUTORS.md. The lab vSRX appears to run without the `junos-ike` package, so IPsec statements it rejected (ESN, `anti-replay-window-size 4096`, IKE blocklists, seeded PSK) are recorded as unresolved, not as syntax errors; PPK could not be checked because the MCP server's API catalog refuses `security key-manager`.

New skills (all 0.1.0 draft):

- **srx-inline-ipsec**: hardware-offloaded inline IPsec on the SRX4700 (Junos 25.2R1+): licence tiers (250/500 Gbps), the single-tunnel AES-256-GCM pattern, PPK (RFC 8784), ESP service offload, IPsec-in-IPsec with inner and outer virtual routers, IPsec over MACsec on 26.2, and offload verification including the hidden PFE slice check. Source: Karel Hendrych and Mark Barrett. No SRX4700 hardware test (#148).
- **srx-remote-access-ikev2**: native IKEv2 clients (Android; iOS and Windows caveats) with RADIUS authorization from the IKE-ID and config-payload pools, and Juniper Secure Connect with JIMS identity landing users in a tenant VRF. Source: Karel Hendrych (#151).
- **srx-sse-ipsec-link**: resilient IPsec from an SRX to HPE SSE POPs: up to five IKE peers per gateway with DPD, dual tunnels with `vpn-monitor verify-path`, fail-open and its risk, returning to the primary POP. Source: Karel Hendrych (#152).
- **vsrx-kvm-deploy** (deployment family): vSRX on generic Linux KVM and HPE hypervisor hosts: RE/PFE core split, pinning and isolation, bridges vs SR-IOV, a 4x100GE server build, and rugged edge recovery, with approval gates on every host change. Source: Karel Hendrych (#153).

Updated skills:

- **srx-mnha** (1.4.0): VRRP over MNHA for platforms without chassis cluster (SRX4700, SRX400), tracking the SRG1 active-signal route; MNHA pair as the EVPN Type-5 border for Juniper and Cisco NX-OS fabrics (ECMP, BFD vs ICMP monitor weights, pre-25.4 vs per-tenant VRF zones, VRF-to-inet.0 leaking, per-fabric primary pinning) (#147).
- **srx-autovpn-full-tunnel** (1.2.0): IKE peer blocklists (23.4+) to revoke one spoke under a shared or seeded PSK, and a strongSwan third-party spoke reference (#146).
- **srx-policy** (1.4.0): user firewall with a ClearPass identity feed (`source-identity`), and multi-tenant CloudATP DNS filtering with per-tenant realms and feeds (#150).
- **srx-cluster-to-mnha** (1.0.5): checked against the side-by-side cluster-vs-MNHA article: interface source NAT now translates to each node's own address (use a VIP pool), and a dual-stack reth is split per family (#149).

## 1.15.0 — No bundled scripts; draft-skill review fixes

Skills now ship Markdown only: the last bundled scripts are replaced by documented procedures. The draft skills get approval gates and a review pass; no skill leaves draft.

- **clearpass-proxmox-deploy** (0.2.3–0.2.5): `console-type.py` and `stream-inflate-zip.py` removed. New references `qemu-sendkey-map.md` (the operator types passwords in noVNC) and `stream-image-to-volume.md` (`bsdtar | dd`, then a size and CRC32 check). Approval gates on `qm create`, the raw volume write, first `qm start` and `qm destroy --purge`; banner, QUALITY.md and README versions reconciled (#131, #132, #133).
- **sd-onprem-proxmox-deploy** (1.2.3): `serve_bundle.py` and its checker removed. The HOWTO serves a one-file webroot with `python3 -m http.server --bind <ip>` after `sha256sum -c`, behind the existing nftables source gate, and checks size and sha256 on the receiving side (#134).
- **Repository**: the grandfathered skill-script exceptions are retired from AGENTS.md, CONTRIBUTING and the install guide (#135).
- **srx-mnha-builder** (0.2.9): hands MNHA IPsec off to srx-mnha-ipsec-builder; approval gates on rescue-save overwrite, undo-stage1, the upstream router change, the uplink disable (now commit confirmed) and failback (#138).
- **srx-mnha-ipsec-builder** (0.1.6): clearing the peer's IPsec SAs has an approval gate and a re-establish check (#140).
- **srx-cluster-to-mnha** (1.0.4): the IPsec-SRG block hands off to srx-mnha-ipsec-builder, with an approval gate (#139).
- **srx-ips** (0.1.7): banner matches the version; `IDP_COMMIT_COMPLETED` is the load signal throughout; the file copy to `/var/tmp` is gated (#142).
- **csrx-proxmox-deploy** (0.1.3): approval gates on the `qm set --cpu` cold restart, the §6 commits and the Docker rollback; the day-2 claim about log access and live policy changes is removed (#141).
- **srx-syslog-logging** (1.1.3): commit-check findings are summarized inline instead of pointing at `docs/skill-tests/`, which does not ship (#137).
- **parsing-firepower-configs** (0.2.4): listed with the drafts in QUALITY.md (#136).

Review of the six draft skills (#143). Documentation fixes only. MCP server claims were checked against the server source (Juniper/junos-mcp-server tag v1.1.1 and `main` at `2fb721a`; mechubsec/rustjunosmcp tag v0.26.0). No device was contacted.

- **srx-ips** (0.1.8): the IDP action list now includes `class-of-service` and gives `mark-diffserv` its value (Juniper CLI reference), and says which actions do not block. The policy-load check polls the `IDP_COMMIT_COMPLETED` syslog event instead of showing `policy-commit-status` as the poll command. MCP notes: v1.1.1 has eleven tools (incl. `add_device`, `reload_devices`) and no connection pool (`JMCP_POOL_IDLE_TIMEOUT` is on `main` only); rust-junosmcp tool counts removed; stale "triage skill" link fixed. Eval scenario 1 uses a real `show configuration` command.
- **srx-mnha-builder** (0.2.10): Step 10 and `verification.md` required the higher-priority node to be ACTIVE after formation, which contradicted Step 9 (Node1 stays ACTIVE with preemption off); the pass criterion now matches. Signal-route checks use placeholders. The release-string check accepts service releases (`-S`). The undo example matches the undo algorithm. MCP notes: `execute_junos_command_batch` exists in v1.1.1; the v1.1.1 rollback row no longer claims a dry run through `load_and_commit_config`; rust-junosmcp confirms only by re-sending the same config, and its idle timeout is fixed, not `JMCP_POOL_IDLE_TIMEOUT`.
- **srx-mnha-ipsec-builder** (0.1.7): MCP notes correct the idle-pool and batch-tool claims for v1.1.1.
- **parsing-firepower-configs** (0.2.5): FMC physical-interface `mode` values are `NONE` (routed), `SWITCHPORT`, `INLINE`, `PASSIVE`, `TAP`, `ERSPAN`. Inline sets enforce the ACP and can drop traffic; passive, ERSPAN and tap interfaces only monitor. HA comes from `devicehapairs/ftddevicehapairs`, with failover and stateful links (not "fabric"). Prefilter `BLOCK` maps to `deny`. `applicationgroups` is marked `[unverified]`, and a Junos "application-set" leftover is removed.
- **clearpass-proxmox-deploy** (0.2.6): the stream and verify commands use `pipefail`; Rollback names the `libarchive-tools` host change.
- **csrx-proxmox-deploy** (0.1.4): `qm create` has an approval gate; the logging step says a policy also needs `then log`.
- **srx-initial-setup** (1.4.4, #144): Stage 5 shows global-policy `set` syntax, with the zones inside `match`. A local model given only SKILL.md wrote `global policy <name> from-zone ... to-zone ...`, which is zone-pair syntax.
- **srx-ips** (0.1.9, #144): the `application-services idp-policy` binding is what activates an IDP policy. The legacy `set security idp active-policy <idp-policy>` is a top-level statement, not a child of `idp-policy`, and commit-checks alongside the binding (vSRX 26.2). A local model asked to "make it the active policy" had written `idp-policy <name> active-policy`.

## 1.14.1 — Agent-guided install prompt

Documentation only. No skill, device syntax or safety gate changed.

- **README**: new *Install with your agent* section with a two-sentence prompt to paste into Claude Code, Codex or Hermes. The agent follows the new [Agent-guided install](guides/agent-install.md) guide: clone the latest release tag, review the installer, checksums, bundled scripts and SKILL.md files before installing, ask which skills and target, show the command, then install and verify (#129).

## 1.14.0 — agentskills.io frontmatter, Juniper Community link fixes

Skill frontmatter now follows the agentskills.io specification, dead and moved source links are fixed, and the README is a short landing page (#120, #122). No device syntax or safety gate changed.

- Juniper Community moved to `community.networking.hpe.com`; every `community.juniper.net` source link now points there. Three `/discussion/` links (srx-nat source NAT parts 1 and 3, SRX340 hairpinning) no longer redirected and had been landing on the forum home page. **srx-mnha-ipsec-builder** cites "MNHA, IPSec and Multiple Routing Instances" again at its live URL. **srx-policy**: the NextGen Web Filtering overview page was removed from Juniper's docs; the citation is kept and points to Feature Explorer and the migrate-to-ng-juniper command page (#127). Bumped: **srx-dynamic-ip-feed** (1.1.2), **srx-mnha** (1.3.11), **srx-mpls-in-flow** (1.0.8), **srx-nat** (1.1.7), **srx-cluster-to-mnha** (1.0.3), **srx-mnha-ipsec-builder** (0.1.5), **srx-policy** (1.3.5).
- **README**: cut to a landing page — pitch, notices, quickstart, a skill table per family, review status. Tips, conversion caveats, the intermediate schema and uninstall moved to [Installation and usage](guides/installation-and-usage.md) (#125).
- **All 34 skills** (patch bump each): frontmatter now follows the agentskills.io spec. `version` and `author` moved under `metadata` (author is a single comma-joined string) and `metadata.verified_on` is one quoted string, matching the rules of the `skills-ref` reference validator (checked offline against its rules, not the tool itself); `metadata.hermes` stays nested because Hermes reads it. `scripts/check-skill-packages.py` enforces the spec (allowed top-level keys, name rules, compatibility length, string-valued metadata) and `scripts/publish-jnpr.py` rewrites the new `metadata.author` line (#122).
- **srx-mnha** (1.3.9), **srx-mpls-in-flow** (1.0.6), **srx-nat** (1.1.5): removed the `?CommunityKey=` tracking query from Juniper community source URLs. It matched gitleaks' `generic-api-key` rule and blocked pushes in repos that vendor these skills (#120).

## 1.13.0 — SRX MNHA IPsec hub builder (draft)

One new draft skill, dynamic-address feeds that survive Security Director, a warning that a commit check confirms a pending commit, and three syntax gaps found by the nightly reposbot commit check (#113–#117).

- **New skill: `srx-mnha-ipsec-builder`** (0.1.2, draft; contributed by jgrizzuti). Builds one route-based IPsec tunnel from a formed MNHA pair, anchored on a floating loopback in SRG1+ with `managed-services ipsec`, to a spoke SRX over a Junos MCP server, with eBGP/BFD over the tunnel and floating statics. Every push, cutover and failover step needs explicit approval, with a dry run, undo files and commit confirmed. Field basis: vSRX 24.4, flat MNHA model; no 26.x run. eBGP over a synced tunnel is outside Juniper's documented pattern and is marked experimental.
- **srx-dynamic-ip-feed** (1.1.0): keep dynamic-address feeds on Security Director-managed SRXs by defining the feed and the policy's dynamic-address match in configuration groups behind a placeholder address. Field-reported; not lab-validated here.
- **srx-ips** (0.1.4), **srx-mnha-builder** (0.2.7), **srx-mnha-ipsec-builder** (0.1.1): commit confirmed is now in Juniper's own junos-mcp-server — [Juniper/junos-mcp-server#34](https://github.com/Juniper/junos-mcp-server/pull/34), merged 2026-11-02, on `main` but in no tagged release yet — so the "junos-mcp-server with commit confirmed" column points to Juniper instead of a third-party fork. All three skills now say that on Junos a `commit check` or `commit` inside a confirm window **confirms the pending commit**: while one is pending on a device, run only read-only commands there (no dry run, commit check or other push). This matters most for srx-mnha-ipsec-builder's self-restoring uplink test, which a stray check would have left permanently disabled. The merged server refuses such calls with `Error: a commit confirmed is pending on <router>…`, and `confirm_commit` reports `No pending commit confirmed` when nothing is pending, which means the change either rolled back or was already confirmed; both messages are documented, with a baseline comparison to tell which. Lab-verified on vSRX 24.4R2.21 (2026-10-05): a dry run inside a 3-minute window made the change permanent on the unguarded server; with the merged guard the dry run was refused and the rollback timer stayed intact.
- **srx-policy** (1.3.3): custom application port ranges are one `low-high` value (`destination-port 8080-8090`); `8080 to 8090` is NAT pool syntax and fails `commit check`. Found by the nightly reposbot commit check.
- **srx-nat** (1.1.4): a from/to context holds one source rule-set; a second one fails `commit check` with only `configuration check-out failed`, so add rules to the existing rule-set. Verified on vSRX 26.2R1.7; found by the nightly reposbot commit check.
- **srx-ips** (0.1.5, draft): shows the security-policy binding (`application-services idp-policy`), says `match application default` belongs only in IDP rules, and names the `Please install the Signature Database` commit-check error. Verified on vSRX 26.2R1.7; found by the nightly reposbot commit check.
- Catalog: 34 skills.

## 1.12.1 — Documentation accuracy fixes

Fixes from a documentation-accuracy review against Juniper/HPE sources (#100–#105, #111). No device syntax or safety gate changed.

- **srx-initial-setup** (1.4.2): `set system services ssh protocol-version v2` is marked redundant (v2 is the default since 11.4; v1 was removed on SRX in 19.3R1/18.3R3) and is not counted as hardening.
- **srx-mpls-in-flow** (1.0.5): after upgrading to 24.2R1+, set `family inet mode packet-based`, commit, **and reboot**; before 24.2R1, `family mpls mode packet-based` also put IPv4 in packet mode. The global packet-mode platform list is attributed to its community source.
- **srx-ipsec-hub-spoke** (1.0.5): the retired hub-and-spoke page is replaced with the "Understanding Hub-and-Spoke VPNs" section of Juniper's IPsec VPN overview.
- **srx-policy** (1.3.2): dead Junos Space and J-Web source links updated; NextGen Web Filtering adds HTTP/2 support in Junos 26.2.
- **srx-ips** (0.1.3, draft): the HPE Threat Labs IPS signature link is kept with a note that it was verified in a browser and blocks automated fetches.
- **srx-advpn**, **srx-autovpn-full-tunnel** (1.1.5): the 24.4R1+ rejection of `ike-user-type` with IKEv2 and PSK is labelled lab-observed and not in Juniper documentation.

## 1.12.0 — MNHA flat form on 26.x, optional ICL encryption, versioning policy

- **srx-mnha** (1.3.8), **srx-mnha-builder** (0.2.6), **srx-cluster-to-mnha** (1.0.1): corrected with lab evidence from a vSRX 26.2R1.7 pair and the vSRX 24.4R1.9 pair (#98, #99). The flat `local-id`/`peer-id` form commits and activates on 26.2R1.7 after the HA-activation reboot; the earlier "26.x requires the grid model" note came from a missing reboot. `grid-id` is optional VMAC/VIP-scale tuning that coexists with the flat form; `local-domain-id`/`domain-size` belong to four-node MNHA. A virtual MAC is opt-in per VIP (`use-virtual-mac`); without it failover is an ARP update to the new active node's physical MAC. Switching mode on 26.2R1.7 required `virtual-ip` index 1 and 2 on unique interfaces (lab-observed).
- **ICL encryption is optional:** recommended when the ICL crosses other networks, fine when local. On default (non-FIPS) vSRX 24.4R1.9 and 26.2R1.7, `ha-link-encryption` is rejected ("can be configure only in FIPS mode"); the builder stops and asks instead of downgrading on its own. Juniper's "must encrypt" statement is quoted in context.
- **Versioning policy:** every skill change bumps its version; v0.x = draft, v1.0.0 and later = validated at least once (lab run, or a completed two-stage review for skills with no device to test). Every README catalog entry shows its real version. Promoted to 1.0.0: `srx-cluster-to-mnha` (lab-validated) and the six reviewed compliance skills. `parsing-firepower-configs` remains a draft (0.2.2).
- **Docs:** the README is about half its former length; "Before you install", "Why these skills exist" and installation/usage moved to `guides/` (published downstream). The install guide recommends letting Claude Code or Codex confirm each skill with AskUserQuestion / request_user_input before running `install.sh --skill`. CONTRIBUTING gains the versioning policy and a "verified a draft skill? open an issue with evidence" request, with an issue template.
- **Accuracy fixes (#97):** parser count wording, a dead `fatcat/converter` link removed, upstream issue references labelled as upstream; the downstream README now says `cd fw-skills-share` after cloning. `srx-advpn` (1.1.4), `srx-autovpn-full-tunnel` (1.1.4), `srx-dynamic-ip-feed` (1.0.5) patch-bumped for the labels.

## 1.11.0 — Chassis cluster to MNHA conversion skill

- **New skill: `srx-cluster-to-mnha`** (0.2.1, reviewed: false). Converts an existing SRX or vSRX chassis-cluster configuration into two node-local Multi-Node High Availability configurations through an SRX-architect interview (mode per segment, SRG design, failure detection, ICL/ICD, config-sync split, platform verdict), with a fidelity report (converted / caveat / manual / unsupported) and a two-part cutover runbook with gates and a rollback box per phase. Offline only: device changes go through `srx-mnha-builder`'s gates, and IPsec-SRG output is operator-applied. Requested in JNPRAutomate/fw-skills-share#1.
- **Lab-verified** end to end on a vSRX chassis cluster (Junos 24.4R1.9, KVM): HA formed and synced, one active node per active/backup SRG throughout, about 75 s outage on the traffic move and about 1 s on a controlled failover. Findings recorded as lab evidence L1–L12, including the vSRX interface rename after leaving the cluster (names shift by one), marker-free `load set` files, the HA-activation reboot, an ICL that formed unencrypted (encryption still recommended for production), and VIPs answering with the active node's physical MAC.
- **srx-mnha** (1.3.4) and **srx-mnha-builder** (0.2.2) hand off cluster conversions to the new skill.
- Catalog: 33 skills, 26 reviewed.

### Also in this release

- **Publishing:** `evals/` is now published to the downstream distribution. The 1.10.0 note said evals are never published; they are still never installed, but `scripts/check-evals.py` ships with `scripts/` and `just lint` fails without them.

## 1.10.0 — Skills restructured to authoring best practice; per-skill evals

Every skill was reviewed against Anthropic's skill-authoring guidance, the agentskills.io specification and this repository's rules, and the gaps were fixed. No device syntax, safety gate or verification procedure changed meaning; every skill takes a patch version bump.

- **Shorter SKILL.md bodies.** The six skills over the recommended 500 lines now sit under it, with detail moved one level down into `references/`: `csrx-proxmox-deploy` 597→455 (`references/gotchas.md`), `srx-ips` 580→482 (`references/commit-and-verification.md`), `sd-onprem-proxmox-deploy` 576→393 (procedure condensed to a staged outline that links the HOWTO, `references/gotchas.md`, new verification checklist), `srx-mnha` 528→459 (`references/srg-details.md`), `srx-dynamic-ip-feed` 512→359 (`references/tls-and-auth.md`), `srx-policy` 511→489 (`references/migration-workflow.md`). Approval, STOP and rollback rules stay inline.
- **Contents lists.** Every SKILL.md and every reference file over 100 lines opens with a `## Contents` list of its sections; every anchor resolves. The shared `intermediate-schema.md` copies remain byte-identical.
- **Parsers:** the Cisco, FortiGate, PAN-OS and SRX application-mapping tables move into each skill's `references/parsing-patterns.md`; `parsing-cisco-configs` gains a worked ACL-to-`services`/`apps` example; the Firepower collection guidance is condensed.
- **firewall-config-conversion:** emitter references no longer point at repository paths of other skills, which do not resolve after a per-skill install; the needed syntax rules are stated inline.
- **srx-mnha-builder:** MCP tools are tied to the Junos MCP server that provides them, with a CLI fallback when none is connected.
- **cis-controls-ngfw-compliance:** the overview drops generic CIS background and states what the skill maps and cannot attest.
- **Evals.** New top-level `evals/` with two or three fresh-session scenarios per skill (prompt, input, must, must not), derived from each skill's own guidance and including a safety or pitfall case. Dev-only: never installed or published. `scripts/check-evals.py` (in `just lint`, with tests in `just test`) requires an eval file for every skill. The scenarios are written but not yet run against an agent.

### Also in this release

- **srx-ips v0.1.2, srx-mnha-builder v0.2.1:** recognize junos-mcp-server with commit confirmed — the [`jgrizzuti/junos-mcp-server`](https://github.com/jgrizzuti/junos-mcp-server) fork, proposed upstream as [Juniper/junos-mcp-server#34](https://github.com/Juniper/junos-mcp-server/pull/34) — as a third server in the capability mapping. It is identified by its `confirm_commit` tool: `load_and_commit_config` always commit-checks first and takes `dry_run` and `confirm_timeout_mins`, `render_and_apply_j2_template` takes `confirm_timeout_mins`, and `confirm_commit` confirms. Both skills warn that re-sending `load_and_commit_config` does not confirm on that server (no diff, no commit). srx-mnha-builder pushes stages there with a 10-minute confirmed commit, both Stage 1 nodes inside one window, and lets an unverified stage roll back instead of pushing an undo. Field-confirmed 2026-10-02 on vSRX 24.4R2.21: dry run left no commit; an unconfirmed 2-minute commit rolled back at +2:45; `confirm_commit` kept the change past the window.
- **Publishing:** never leave bytecode in the staged export tree; gate() now fails-closed on any .pyc or __pycache__.
- **Publishing:** the JNPR downstream keeps its own secret-scan workflow; rust-junosmcp is named without its org.
- **Contributors:** added top-level `CONTRIBUTORS.md` listing the maintainer and contributors, linked from README and CONTRIBUTING.
- **Publishing:** `.gitleaks-vendor.toml` is now published alongside `.gitleaks.toml` so the downstream secret scan can load its vendor rules; the gate now fails if any published gitleaks config extends a file that is not present.
- **Codex review gate:** quota errors and interrupted runs now exit non-zero instead of falsely passing.

## 1.9.0 — SRX MNHA pair builder; skills work with any Junos MCP server

New draft skill **srx-mnha-builder** (#83, reworked in #84 and #86), and `srx-ips` no longer tied to one MCP server (#85). The catalog grows from 31 to 32 skills.

- **Skills are Markdown only.** `install.sh` is the only executable shipped to users; see `AGENTS.md`. The scripts in `clearpass-proxmox-deploy` and `sd-onprem-proxmox-deploy` are grandfathered and tracked for removal in `TODO.md`.
- **Repaired #83 merge damage:** restored the 1.8.0 release notes and the LF endings of `scripts/test-runtime-intake-validator.py`.

**srx-mnha-builder** v0.1.0 (renamed from `srx-mnha-mcp-builder` before first release), a draft skill that builds a new two-node SRX/vSRX Multi-Node High Availability pair end-to-end through a Junos MCP server (Juniper junos-mcp-server or rust-junosmcp). Contributed by Javier Grizzuti (@jgrizzuti) from lab work. The catalog gains one skill, from 31 to 32. Design theory and troubleshooting of a running pair stay in `srx-mnha`; this skill covers the build order and works with either MCP server.

**srx-mnha** v1.3.2 corrects the claim that SRG interface monitoring requires a monitor-object; the bare `monitor interface` form commit-checks on vSRX 26.2R1.7.

- Mode selection (routing, switching/default-gateway, hybrid) and ICL choice (dedicated or shared loopback, optionally encrypted with HA link encryption) during setup; the ICL pre-shared key is set by the user on each node and never passes through the pair sheet, chat, or MCP. Design content defers to `srx-mnha` to avoid duplication.
- One pair sheet used to write per-node stage files from a Markdown stage reference (`references/config-stages.md`) with substituted placeholders (underlay, HA stanza in the flat ≤24.x or grid 26.x model, eBGP signal-route export) plus undo files computed against the device baseline, with a pre-push checklist that blocks management-plane changes, broad host-inbound permissions, a missing ICL BFD permit, a missing activeness probe in routing mode, and export terms without route filters.
- Device dry runs of each stage, separate approval gates for the push, the HA-activation reboot (performed by the user), eBGP, and the failover test.
- Verification reference with formation pass criteria, a diagnostic tree for dual-ACTIVE or Conn State DOWN, and a role-consistency invariant (SRG1 role, VIP, signal route, upstream path selection) re-checked after every failover.
- Server capability mapping: each workflow step (dry run, push, confirm commit, diff, batch commands) mapped to both Juniper junos-mcp-server and rust-junosmcp tools, with commit confirmed and change-set flow where the server supports them.
- Packaged to repository standards — frontmatter, runtime intake, Codex metadata, inventory and installer entries. Lab hostnames and addresses were replaced with neutral node names and RFC 5737 documentation addresses.

Field-confirmed 2026-09-25 on a vSRX 24.4R2.21 hybrid pair (flat model, encrypted ICL): formation, planned failover and failback, and an unplanned uplink failure with BFD 500 ms × 3. The grid-model `vpn-profile` placement for an encrypted ICL on 26.x is not yet confirmed on a device; the skill defers to the device dry run there.

**srx-ips** v0.1.1: Generalized the skill to work with any Junos MCP server that exposes core operational and configuration capabilities, not just Juniper's junos-mcp-server. The MCP server capabilities reference (`references/mcp-server-notes.md`) now documents both Juniper junos-mcp-server v1.1.1 and rust-junosmcp v0.19.0+ with a capability mapping table covering commit check, confirmed commits, change sets, and rollback. All skill text refers capability-first ("where the MCP server supports it") instead of naming one specific server. No change to device syntax, safety gates, or verification procedures.

**Checks:** `check-skill-packages.py` now fails frontmatter values YAML cannot parse (an unquoted `: `, a ` #`, or a character that cannot start a plain scalar), with tests in `scripts/test-skill-packages.py`.

## 1.8.0 — Pinned, checksum-verified installs

The installer no longer installs whatever `main` currently holds. It installs a pinned release tag and verifies the skill payload before copying anything (#77).

- **Pinned release ref.** `install.sh` defaults to this tag (`v1.8.0`) and refuses a moving ref (a branch or `HEAD`); `--ref` accepts `vX.Y.Z` tags only. The `curl | bash` install is no longer offered — clone the tag (or download its tarball) and run `./install.sh` from it.
- **Checksum manifest.** `skills/CHECKSUMS.sha256` lists every file under `skills/`. The installer aborts on a missing or empty manifest, a malformed or `..`/absolute line, any hash mismatch, any file present but not listed (including a nested file named `CHECKSUMS.sha256`), and any symlink in the payload. Regenerate with `scripts/gen-checksums.py`; `scripts/check-checksums.py` verifies it in CI.
- **Signatures are not implemented yet.** `FWSKILLS_REQUIRE_SIGNATURE=1` fails closed until they are; the manifest proves integrity against the tag, not authorship.
- **srx-policy 1.3.0** covers Branch SRX after SRX345 validation (#73). `srx-ips` credits @jgrizzuti as an author (#74).
- **Hygiene:** lab subnets replaced with RFC 5737 documentation addresses (#76); shared gitleaks vendor rules (#75); the secrets check now uses the shared mechubsec gitleaks workflow (#80); links point at the `mechubsec` organization (#79).

## 1.7.0 — SRX IPS skill (draft)

**srx-ips** v0.1.0, a draft skill merging IPS detection triage and custom signature authoring. Contributed by Javier Grizzuti (@jgrizzuti) in #70 from lab work against Juniper's junos-mcp-server, revised before merge, then merged into a single skill. The catalog gains one skill, from 30 to 31.

Covers IPS detection triage — build the active rule table, read logs safely, monitor-to-enforce escalation behind an approval gate — and custom signature design with read-only coverage checks, context/direction/binding choice, false-positive-aware patterns, `commit check` validation, and monitor-mode proof before enforcement.

- Packaged to repository standards — frontmatter, runtime intake, Codex metadata, inventory and installer entries.
- The installer now automatically removes the three retired skill directories (`srx-idp-triage`, `srx-custom-signature-builder`, and `srx-idp`) on every install or uninstall run, regardless of which skills are selected. Existing installations are cleaned up automatically on the next `./install.sh` run. Manual equivalent for anyone who does not re-run the installer: `rm -rf <skills-dir>/srx-idp-triage <skills-dir>/srx-custom-signature-builder <skills-dir>/srx-idp`.
- Safety gates: no `clear log` without archiving and separate approval; no commit used as an attack-name lookup (`show security idp attack detail` and `commit check` instead); commits use a rollback window, and the plain commit in junos-mcp-server's `load_and_commit_config` is called out.
- Lab signatures moved to a reference file with false-positive warnings.
- Juniper junos-mcp-server behavior moved to a version-labelled reference file.

Hardware validation on 2026-09-23 (SRX345, Junos 21.2R3-S6.11) falsified three documented claims and found one mandatory statement the skill had omitted:

- **`commit check` does not reject an unknown predefined attack name** — it accepted `"Non-Existent-Attack"` silently, making passive validation unusable. The skill's `commit check` validation strategy is removed, and the remaining attack-name lookup remains read-only via `show security idp attack detail`.
- **`minimum-port` is not required on `protocol-binding tcp`** — an unbounded binding committed cleanly, contradicting both the skill's rule and the vendor documentation the skill had cited. The skill's minimum-port requirement is removed.
- **No flow-type statement is required** — signatures with no explicit `ip` or `service` flow type committed and became active without it. The skill's flow-type requirement is removed.
- **`direction` is mandatory** — every signature lacking it was rejected at commit with `direction statement missing`. The skill now requires `direction client-to-server` or `direction server-to-client` and explains the scoping semantics: client-to-server applies the pattern to the flow initiator's data, server-to-client to the responder's.

Remaining `[unverified]` items are tracked as a vSRX validation gate in [TODO.md](./TODO.md).

## 1.6.0 — cSRX container firewall deployment on Proxmox

**csrx-proxmox-deploy** v0.1.0, a new skill — deploying a Juniper cSRX container
firewall on Proxmox VE, written from an end-to-end build rather than from vendor
documentation. Ships as a **draft**: validated by execution on Proxmox VE 9.2.20
with cSRX 26.2R1.7 in both secure-wire and routing modes, and not validated on any
other cSRX release or a second estate.

The build's value is in failures that do not announce themselves, so every entry
leads with the observed symptom. The two most expensive:

- **`--cpu host` is mandatory.** Proxmox's default CPU model does not expose SSSE3,
  and `srxpfe` initialises DPDK's EAL even at `CSRX_PACKET_DRIVER=interrupt`.
  Without it the container stays `Up`, every control-plane daemon looks healthy,
  and there is no forwarding plane at all — presenting as
  `usp_ipc_client_open: failed to connect to the server`.
- **Docker macvlan needs `-o macvlan_mode=passthru`.** `bridge` mode never delivers
  unicast frames addressed to a foreign MAC regardless of promiscuous flags, which
  is exactly what cSRX does in secure-wire.

Also records the `CSRX_*` surface split by env-driven versus silently hardcoded
(`CSRX_JUNIPER_CONFIG` discards any `-e` value; `CSRX_JUNOS_CONFIG` is the real
knob), how to rediscover that table for a future release, cSRX's operational CLI
gaps against vSRX, and a verification methodology built on the rule that every
check must be capable of the opposite result.

Undocumented in any vendor material available for this build, cSRX 26.2R1.7 carries a
`CSRX_CRPD` hook and a Linux-FIB-to-Junos-FIB route-import path. It is recorded as
read from the image and **never executed**.

Verified with a clean-context retrieval test: 9 of 10 diagnostic questions
answerable from the skill alone.

## 1.5.0 — SRX NTP process statement, documentation integrity, inventory enforcement

**srx-initial-setup** v1.4.0 and **sd-onprem-proxmox-deploy** v1.2.0 — the hidden
`set system processes ntp enable` statement, and the correct way to read it.
Backed by a live run across 18 reachable SRX/vSRX devices on Junos 24.2R2-S5.3
(SRX345 hardware), 24.4R1.9, 25.4R1.12, and 26.2R1.7, documented in
[the NTP process validation](./docs/skill-tests/2026-08-27-srx-ntp-process-enable-live-validation.md).
Read-only operational commands plus non-activating `commit check`; no
configuration was activated on any device.

`srx-initial-setup` did not mention the statement at all. It configured NTP
servers, then asserted at Stage 2 verification that an association should show
`*` — with no branch for the case where it never does. `mgmt.ntp-absent` is
`blocking`, so an operator hitting that had the run stall with no remedy in the
document. It now proposes `set system processes ntp enable` alongside the
servers, explains that `[edit system processes]` is hidden from CLI completion
(it does not tab-complete, which is why it gets skipped), and adds a
path-first troubleshooting sequence — route, ping, return path through source
NAT, host-inbound-traffic, and only then the daemon.

**The statement's absence is not the same as `disable`, and the skills no longer
gate on its presence.** The validation run set out to confirm that Junos 24 and
later require it, and did not reproduce that: `srx345` on 24.2R2-S5.3 and
`lab-vsrx-2` on 24.4R1.9 carry no `system processes` configuration at all, run
`ntpd`, and hold a selected peer at `reach 377` with sub-millisecond offset.
Three 24.4 devices that were *not* synchronizing looked like corroboration until
the path was checked — all three had no default route and returned
`ping: sendto: No route to host`, making them `mgmt.default-route-absent` rather
than an NTP fault. What the run does establish is that the statement is a real
enable/disable toggle across 24.2–26.2: `commit check` accepted `ntp enable` on
SRX345 hardware and on 24.4R1.9, and the opposing `ntp disable` on 26.2R1.7.
So three configured states get three readings — `enable` present is correct,
absent is unset and must not be reported as broken, and `disable` present is a
fault to correct. No activating write was performed, so the runtime effect of
`disable` is carried as inferred rather than measured.

`sd-onprem-proxmox-deploy` already carried the statement in its §4a onboarding
gate and described it as "required", listing its presence as a hard gate. That
would have failed both devices above while they were genuinely synchronized —
the same false-negative the skill already warns about for `clock_sync`.
Reclassified to supporting evidence, with `ntp disable` present as the hard
fail. The pass/fail gate in both skills is `show ntp associations`: a `*` peer
with non-zero reach and an acceptable offset.

Stage 2 verification in `srx-initial-setup` gains the evidence table and the
rule that `sync_ntp` alongside `no_sys_peer` is not proof of synchronization.
Entry-state assessment now reads `system processes` separately, because
`show configuration system` alone will not prompt an operator to look for a
hidden hierarchy. `write-safety.md` notes that its existing "never enable NTP in
the commit whose rollback timer you are relying on" rule covers this statement
too — on a device where the daemon was suppressed, this is the statement that
starts the clock moving.

### Documentation integrity and inventory enforcement

Repository maintenance, landed alongside the NTP work. No skill body changed;
every package is byte-identical apart from the five parser README files.

**Six documented counts had drifted from the repository they describe.** The
README review badge said 25/29 while its own catalog body said 26 of 29; the
reproduced installer help said "Install all 24 skills" against a real 29; the
combined description surface was pinned at ~8,400 characters and measures
9,719; and QUALITY.md, `skills/SHARED-SCHEMA.md` and all five schema preambles
still described four parser schemas when `scripts/check-shared-schema.py` has
been comparing five since `parsing-firepower-configs` landed. SHARED-SCHEMA.md
also omitted Firepower from its synchronization instructions, telling
maintainers to update four of the five copies.

**The five parser READMEs were Claude-Code-only.** Each showed one `/name`
invocation and a single `cp -r` into `~/.claude/skills`, though the installer
has supported Codex and Hermes for several releases. They now name the
invocation per runtime, lead with `./install.sh --skill`, and carry file trees
regenerated from disk — every package ships `agents/openai.yaml` and
`references/runtime-intake.md`, and none of the five listed either.
`parsing-firepower-configs` additionally pointed at a
`fixture-minimal-input.json` that has always been `.md`.

**`skills/inventory.json` is now the authoritative inventory.** One entry per
skill with its family and reviewed status, no totals written down, and
`scripts/check-inventory.py` fails when it disagrees with the directories on
disk, `install.sh`, `check-installer.py`, the README badge and body, the
parser and schema counts, or `install.sh --help`. `check-skill-packages.py`
reads its expected names from it, which removed a duplicate
`sd-onprem-proxmox-deploy` that a `frozenset` had been hiding.

**`install.sh` is shellcheck-clean and still Bash 3.2-compatible.** Seven
SC2207 array assignments and three SC2076 membership tests are resolved. The
membership tests became a literal `contains_element` helper rather than
unquoted regexes, which would have matched `.` in filesystem paths as any
character. Deduplication uses a read loop, not `mapfile`: mapfile is a Bash 4
builtin, and the documented `curl … | bash` path still runs under macOS's
stock Bash 3.2.

**New checks.** `scripts/check-markdown-links.py` resolves relative links in
tracked Markdown while deliberately ignoring fenced blocks and inline code,
since historical plans embed snippets whose targets belong to another file.
`just lint` gains the inventory and link checks, `just test` gains their unit
tests, and a new `just shell` recipe runs shellcheck; `guard` now includes it.

Validated with `just fmt`, `lint`, `test`, `shell`, `guard`, `security`,
`release-check` and `e2e`, all exiting 0.

## 1.4.0 — parsing-firepower-configs skill

New skill: **[parsing-firepower-configs](./skills/parsing-firepower-configs/SKILL.md)** v0.1.0 — parses Cisco Secure Firewall (Firepower) FMC- and FDM-managed JSON exports into the shared vendor-neutral intermediate schema. The repository previously claimed FTD coverage but delivered it only for the ASA-style LINA form; this closes the NGFW-layer gap that `firewall-config-conversion` and `firewall-best-practices-audit` had both explicitly deferred. The split from `parsing-cisco-configs` is on **grammar, not product name** — both artifacts are "Cisco FTD" to a human, but an FMC JSON export and a LINA `show running-config` share no parseable syntax. `parsing-cisco-configs` keeps ASA and FTD-LINA and now hands off explicitly in both directions.

Emits the existing shared schema unchanged. Firepower's Prefilter → Mandatory → Default → inheritance chain flattens into a single merged `_rule_index` with provenance in `metadata`, following the Panorama precedent, so there is no schema edit and no ripple into the audit, conversion, or diff skills. All five `intermediate-schema.md` copies remain byte-identical.

- **Multi-endpoint collection guidance.** No single FMC endpoint returns a complete configuration. `references/config-format.md` documents a five-phase dependency-ordered sequence — `accesspolicies/{containerUUID}/accessrules` cannot be fetched before `accesspolicies` yields the `containerUUID`, and per-device interfaces and routing need the `deviceUUID` — plus a 15-row completeness checklist stating what silently breaks when each endpoint is skipped.
- **MONITOR is non-terminal.** A MONITOR rule logs and continues; the shared schema has no non-terminal action. Every MONITOR rule emits a warning and the fixture asserts it, because a naive `allow` mapping tells downstream audit a rule matches and stops when it does not.
- **Paging truncation is a first-class hazard.** A reported total exceeding the items present marks the collection incomplete rather than parsing page one as a whole rulebase.
- **`.sfo` bundles and PDF policy reports are refused, not half-parsed** — undocumented for third-party parsing, so support cannot be claimed under the repository's evidence rule.
- Ships **outside** the two-stage review, disclosed in README and QUALITY.md. Roughly 30% of the endpoint material carries inline `[unverified]` markers: cisco.com returned HTTP 403 to automated access, so sourcing fell back to DevNet and community documentation, and the reference separates what was attempted from what was actually consulted.

**srx-initial-setup** reclassified as reviewed — **26 of 29** skills, up from 25. Validation was by execution rather than document review, on the precedent already set by `srx-chassis-cluster-proxmox`: an end-to-end run against a live SRX345 (`lab-srx345`, Junos 21.2R3-S6.11, 2026-08-25) exercising both read and write paths, which found 23 defects and promoted the skill 1.1.0 → 1.3.0. Rollback-on-verification-failure, the other Branch SKUs, and all campus and datacenter platforms remain unvalidated on hardware. The catalog had still been describing the skill at 1.0.0 with no device validation performed.

Catalog accuracy: skill counts corrected to the measured 29 across README, SKILLS.md, QUALITY.md, and a hardcoded literal in `scripts/check-installer.py` that reported a count it never computed. A second README count statement was contradicting the first, and its exceptions list had been understating what has not been reviewed.


## 1.3.0 — srx-initial-setup policy model opt-out

**srx-initial-setup** v1.1.0 — adds explicit zone-to-zone policy opt-out to align with `srx-policy` skill's enforced global-policy contract. The baseline policy is generated as global policy; when a zone-pair exception applies (existing-estate compatibility, isolated exceptions clearer as zone-pair policies, or customer standards requiring zone-pair contexts), the policy stage routes to `srx-policy` for zone-pair design on non-Branch platforms (Branch SRX zone-pair policy is unowned). Adds runtime intake question `sis_policy_model` to confirm the architecture before generating the baseline.

## 1.2.0 — srx-initial-setup skill

New skill: **[srx-initial-setup](./skills/srx-initial-setup/SKILL.md)** v1.0.0 — first-time SRX bring-up from factory-default or zeroized state to a reachable, zoned, screened, and minimally policied device. Automates Day-0 and Day-1 setup for Branch SRX300/400, campus SRX1600/4120, and datacenter SRX4300/4700/5000 platforms. At 1.0.0 this skill is written from vendor documentation and existing verified repository references; no device validation has been performed. Validation against vSRX and against SRX345, SRX1600, and SRX4700 hardware is deferred to a later release. Key features:

- Assess-first architecture: read-only entry-state assessment classifies device into one of five states before proposing any writes
- Dependency-ordered gap model: closes only the gaps that are actually open, making the skill idempotent
- Per-stage approval gates with confirmed commit and rollback timers on all lockout-risk changes
- Branch factory-default handling: removal of shipped zones, DHCP server, and permissive policy only after replacement management path is verified
- Five stages: access and recovery, management plane, interfaces and zones with host-inbound-traffic, starter IDS screens, and minimal baseline policy
- Entitlement readout across three independent axes (entitled, configured, active) that routes to sibling skills for license mutation and feature configuration

## 1.1.1 — README split

Documentation only. No skill content changed, and every skill keeps the version it
carried in 1.1.0.

- `README.md` trimmed from 783 to 494 lines.
- Per-skill detail for the compliance and SRX operational playbooks moved to
  [`SKILLS.md`](./SKILLS.md).
- The v1.1.0 parser notes below moved out of the README into this file.
- The 21-row intermediate-schema table condensed to prose plus a link at its canonical
  copy, `skills/parsing-srx-configs/references/intermediate-schema.md`.
- Usage examples cut from eleven to five; each skill's own `SKILL.md` carries worked
  examples for its topic.
- `SKILLS.md` and `CHANGELOG.md` added to the downstream publish allowlist, without
  which the published README would link to two files that were never published.

## 1.1.0 — parser improvements from fatcat/converter

Version 1.1.0 of these skills incorporates parsing improvements identified by analyzing the fatcat/converter JavaScript parsers. The following areas were significantly enhanced based on fatcat's implementation:

**All Skills:**
- Cross-vendor L7 application mapping with 240+ canonical apps, confidence scores, and categories (web, collaboration, email, remote-access, network-mgmt, database, cloud-storage, streaming, voip, auth, tunnel, security, and more)
- Application and Application Group schema definitions with resolution algorithm (vendor-name → canonical → target-vendor)
- Per-vendor application name mapping tables (JunOS `junos-*`, FortiOS uppercase names, PAN-OS unique names like `ssl`/`web-browsing`, ASA port-to-app inference)
- Expanded intermediate schema with `applications`, `application_groups`, `system`, `virtual_routers`, `admin_users`, `vpn_tunnels`, `ospf_config`, `bgp_config`, `dhcp_config`, `residual_raw` definitions
- IPv6 support throughout (addresses, routes, interface IPs, ICMPv6 services)
- Full VPN/IPsec parsing with IKE/IPsec proposal chain resolution and weak algorithm detection
- Detailed OSPF/OSPFv3 parsing (areas, interface-level settings, authentication, redistribution)
- Detailed BGP parsing (per-neighbor attributes, timers, route-reflector, redistribution)
- DHCP server and relay configuration with pool/reservation detail
- System config extraction (hostname, DNS, NTP, management services)
- Admin user parsing with SSH key migration and role mapping
- Interface parsing (types: LAG, loopback, tunnel, VLAN; IPv6, MTU, DHCP client, subinterfaces)
- Residual/unhandled config capture and categorization
- Version detection from config headers

**Cisco ASA (parsing-cisco-configs):**
- Port-to-application inference table (protocol+port → canonical app) for cross-platform conversion
- ASA named port keyword mapping (www→80, domain→53, etc.)
- ACL remark attachment to next rule as comment
- Anonymous object creation for inline ACL addresses
- Source port parsing in ACLs
- DHCP server commit trigger pattern (`dhcpd enable`)
- Management access protocol tracking per zone
- VTI tunnel interface assembly with IPsec profile resolution

**FortiGate (parsing-fortinet-configs):**
- FortiOS application name resolution table with application groups and compound proposal parsing
- Wildcard/wildcard-fqdn type conversion (to network/fqdn)
- FortiLink interface filtering
- Allowaccess classification into management services vs routing protocols
- Zone building priority 3 for unzoned interfaces with IPs
- Policy field defaults documentation
- Central SNAT field name variants (`natippool`)
- Tokenizer documentation for quoted multi-value lines
- VPN IPsec phase1/phase2 compound proposal parsing (`aes256-sha256`)

**PAN-OS (parsing-palo-configs):**
- Full PAN-OS application resolution with 4-step pipeline (service check → app-group check → custom app check → canonical lookup)
- `application-default` service decomposition guidance
- Set-format (`show config flat`) input support with auto-detection
- URL categories on security policies
- Application group vs service object resolution in policy application field
- `drop` → `deny` action mapping with warning
- Management interface construction from deviceconfig
- Subinterface zone backfill from parent
- Service and service-group description extraction

**SRX (parsing-srx-configs):**
- 33-entry JunOS predefined application mapping table (`junos-*` → canonical)
- Application-set vs application-group distinction with mixed-set splitting
- Improved format detection heuristic (stanza-name check vs line counting)
- 6 hierarchical-to-set normalization rules for impedance mismatches
- Zone-attached address book migration to global scope
- `ip-prefix`/`ipv6-prefix` keyword handling
- `reject` → `deny` action mapping fix (was incorrectly mapped to `reset-both`)
- Routing instances / VRF support
- `qualified-next-hop` (floating statics) and `discard` (null routes)
- Full IKE/IPsec object chain resolution
- NAT destination port matching and pool-based translations
- MNHA (multi-node HA) detection
- Unit-0 interface name normalization
- Cluster interface (reth/fab) exclusion
