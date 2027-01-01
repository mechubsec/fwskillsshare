<!-- brand:header:start -->
<p align="center"><img src="docs/assets/mechub-mark.svg" width="64" alt="mechub mark"></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/core-axiom.svg">
    <img src="docs/assets/core-axiom-light.svg" width="604" alt="Core axiom: Deterministic decides. The model explains. A human approves.">
  </picture>
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/fwskillsshare-wordmark.svg">
    <img src="docs/assets/fwskillsshare-wordmark-light.svg" width="390" alt="fwskillsshare">
  </picture>
</h1>

<p align="center">a mechub project — firewall skills for network &amp; security engineers</p>

<p align="center">
  <img alt="skills" src="https://img.shields.io/badge/skills-36-BA3909">
  <img alt="reviewed" src="https://img.shields.io/badge/reviewed-21%2F36-393834">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-393834">
  <img alt="vendors" src="https://img.shields.io/badge/vendors-Cisco%20%C2%B7%20Fortinet%20%C2%B7%20Palo%20Alto%20%C2%B7%20Juniper%20%C2%B7%20Check%20Point%20%C2%B7%20SonicWall%20%C2%B7%20OPNsense%20%C2%B7%20HPE%20Aruba-393834">
</p>
<!-- brand:header:end -->

Agent skills for real firewall work: parsing, auditing, converting, running Juniper SRX, and deploying Security Director On-Prem and ClearPass. They pin the agent to device-checked vendor syntax (the Check Point, SonicWall and OPNsense parsers are untested drafts), one shared schema across seven vendors, and compliance mappings that don't overpromise. Copy the two you need or all 36.

<!-- brand:disclaimer:start -->
> **Unofficial / community project.** Not affiliated with, endorsed by, or supported by Cisco, Fortinet, Palo Alto Networks, Juniper Networks, Check Point, SonicWall, OPNsense, or HPE. See [License and Provenance](#license-and-provenance) for the full notice and the trademark disclaimer.
<!-- brand:disclaimer:end -->

<a id="compliance-notice"></a>
> [!WARNING]
> **Compliance skills are review aids, NOT audits.** The two compliance skills (`ngfw-compliance` for PCI DSS, HIPAA, CMMC / NIST SP 800-171, CIS Controls, ISO/IEC 27001 and SOC 2, and `srx-disa-stig-compliance` for DISA STIG) help you map firewall configuration to controls, spot gaps and organize evidence. They are **not** a compliance audit, assessment, certification or attestation, and **not legal advice**. Their output does not show that any system is compliant. Only a qualified assessor (QSA, C3PAO, CPA firm, certification body, Authorizing Official) or your legal/compliance counsel can decide that, and they assess the whole environment, not one firewall. Have a qualified person review the output before you rely on it or give it to an auditor, customer or regulator.

## Migrating firewall configs between vendors after Palo Alto Expedition

Palo Alto stopped supporting Expedition in January 2025. It moved other vendors' configs onto PAN-OS. If you are moving **to PAN-OS, FortiGate, Cisco ASA/FTD or Juniper SRX**, the `firewall-config-conversion` skill here drafts the target config with a fidelity report. The source can be any of those four, or Check Point, SonicWall or OPNsense (untested draft parsers; only the OPNsense one was checked, on one lab firewall). It needs an AI agent such as Claude Code or Codex. If you are moving **to Juniper SRX only**, from a wider set of sources (also Huawei USG, AWS, Azure, GCP), see [firewallintentconverter](https://github.com/mechubsec/firewallintentconverter), a browser tool that outputs SRX and nothing else. Both produce drafts for review, not production configs.

**Steps**

1. Install the skills ([Quickstart](#quickstart)) and read [Before you install](./guides/before-you-install.md): pasting a config discloses it to whoever runs your model, and a pasted config is untrusted input.
2. Paste the raw config. The agent parses it with the matching skill ([parsing-cisco-configs](./skills/parsing-cisco-configs/SKILL.md), [parsing-fortinet-configs](./skills/parsing-fortinet-configs/SKILL.md), [parsing-palo-configs](./skills/parsing-palo-configs/SKILL.md), [parsing-srx-configs](./skills/parsing-srx-configs/SKILL.md), [parsing-checkpoint-configs](./skills/parsing-checkpoint-configs/SKILL.md), [parsing-sonicwall-configs](./skills/parsing-sonicwall-configs/SKILL.md) or [parsing-opnsense-configs](./skills/parsing-opnsense-configs/SKILL.md)) into the shared schema. The conversion skill never re-implements parsing.
3. Name the target vendor. If you do not, the skill asks before it emits anything.
4. Read the output: the target-native config with inline `# CAVEAT:` comments where a translation is lossy, then a per-section fidelity report. Each section is `converted`, `converted-with-caveats` or `manual-not-converted`, followed by the manual items you must do on the target.
5. Review the draft and apply the manual items yourself. Nothing here commits to a device; changes need your explicit approval.

**What you get.** Rule and NAT order are preserved. Pre-shared keys, certificates and admin passwords are never emitted; they become placeholders plus a manual item to re-key on the target. The skill's own pitfalls list names zones versus security levels, App-ID versus port-based services, and routing-instances versus contexts or vsys as places where a 1:1 mapping does not exist.

**What it does not replace.** Sources are limited to vendors that have a parser in this repo; Huawei USG and the cloud formats have none. Check Point, SonicWall and OPNsense are sources only, not targets. Output is never production-ready. Parsing, auditing and diffing are separate skills ([firewall-best-practices-audit](./skills/firewall-best-practices-audit/SKILL.md), [firewall-config-diff](./skills/firewall-config-diff/SKILL.md)). Skill details: [firewall-config-conversion](./skills/firewall-config-conversion/SKILL.md).

## Quickstart

Read [Before you install](./guides/before-you-install.md) first: skills are instructions your agent follows, and pasted configs are untrusted input.

```bash
git clone --branch v1.19.0 --depth 1 https://github.com/mechubsec/fwskillsshare.git
cd fwskillsshare
./install.sh --family srx --target claude   # a family: parsers | srx | tooling | compliance | deployment
```

Install only what you need: a whole family as above (repeat `--family`), single skills with `--skill NAME`, or everything with `--all`. Run `./install.sh` with no arguments to pick interactively.

The installer checks every file against `skills/CHECKSUMS.sha256`. Run it from a release tag: from a local checkout it installs what is checked out, and warns if that is not a clean release. Choose a target — Claude Code, Codex, Hermes, or all three — then paste a config or name a vendor and the right skill loads itself. Flags, manual install, tips and uninstall: [Installation and usage](./guides/installation-and-usage.md).

### Install with your agent

Paste this into Claude Code, Codex or Hermes:

```text
Install the firewall skills by following https://github.com/mechubsec/fwskillsshare/blob/main/guides/agent-install.md. Install from the latest release tag, not main. Run the security checks before installing, ask me which skills and which agent to install for, and show me the command before you run it.
```

The agent follows [Agent-guided install](./guides/agent-install.md).

## Reference

**36 skills** across five families, all model-invoked. Call one explicitly with `/srx-nat` (Claude Code, Hermes) or `$srx-nat` (Codex). Versions: v0.x is a draft; v1.0.0 and later has been validated at least once ([details](./CONTRIBUTING.md#skill-versions-and-drafts)). Longer notes on the compliance and SRX playbooks are in [SKILLS.md](./SKILLS.md).

### Config parsers

Normalize a vendor config into the shared schema that everything else builds on.

| Skill | Version | What it does |
|---|---|---|
| [parsing-checkpoint-configs](./skills/parsing-checkpoint-configs/SKILL.md) | 0.1.4 draft | Check Point R80+ `show` exports, ShowPolicyPackage and Gaia clish. **Untested on real exports** |
| [parsing-cisco-configs](./skills/parsing-cisco-configs/SKILL.md) | 1.1.12 | Cisco ASA and FTD `show running-config` |
| [parsing-firepower-configs](./skills/parsing-firepower-configs/SKILL.md) | 0.2.12 draft | Cisco Secure Firewall FMC/FDM JSON exports |
| [parsing-fortinet-configs](./skills/parsing-fortinet-configs/SKILL.md) | 1.1.13 | FortiGate / FortiOS `show full-configuration` |
| [parsing-opnsense-configs](./skills/parsing-opnsense-configs/SKILL.md) | 0.1.4 draft | OPNsense `config.xml` and firewall REST API JSON. **Untested apart from one lab firewall** |
| [parsing-palo-configs](./skills/parsing-palo-configs/SKILL.md) | 1.1.12 | PAN-OS and Panorama, XML or set format |
| [parsing-sonicwall-configs](./skills/parsing-sonicwall-configs/SKILL.md) | 0.1.4 draft | SonicWall SonicOS 7 API JSON and CLI exports. **Untested on real exports** |
| [parsing-srx-configs](./skills/parsing-srx-configs/SKILL.md) | 1.4.8 | Juniper SRX / Junos, `display set` or hierarchical |

### SRX operational playbooks

Junos commands, design guidance, verification and troubleshooting.

| Skill | Version | What it does |
|---|---|---|
| [srx-initial-setup](./skills/srx-initial-setup/SKILL.md) | 1.4.13 | First-time bring-up of a new or factory-reset SRX |
| [srx-policy](./skills/srx-policy/SKILL.md) | 1.4.7 | Security policy, AppID/AppFW, web filtering, SecIntel, hit counts |
| [srx-nat](./skills/srx-nat/SKILL.md) | 1.1.11 | Source, destination, static NAT, NAT64, CGN, hairpin, proxy ARP |
| [srx-ips](./skills/srx-ips/SKILL.md) | 0.1.14 draft | IDP detection triage and custom signatures via a Junos MCP server |
| [srx-mnha](./skills/srx-mnha/SKILL.md) | 1.4.7 | Multi-Node High Availability design and troubleshooting |
| [srx-mnha-builder](./skills/srx-mnha-builder/SKILL.md) | 0.2.16 draft | Build a new MNHA pair end to end via a Junos MCP server |
| [srx-cluster-to-mnha](./skills/srx-cluster-to-mnha/SKILL.md) | 1.0.10 | Convert a chassis-cluster config to MNHA (offline) |
| [srx-mnha-ipsec-builder](./skills/srx-mnha-ipsec-builder/SKILL.md) | 0.1.13 draft | Route-based IPsec from an MNHA hub to a spoke |
| [srx-inline-ipsec](./skills/srx-inline-ipsec/SKILL.md) | 0.1.3 draft | SRX4700 inline IPsec, IPsec-in-IPsec, IPsec over MACsec |
| [srx-remote-access-ikev2](./skills/srx-remote-access-ikev2/SKILL.md) | 0.1.6 draft | Native IKEv2 (Android) and Juniper Secure Connect remote access |
| [srx-sse-ipsec-link](./skills/srx-sse-ipsec-link/SKILL.md) | 0.1.3 draft | Resilient IPsec from an SRX to HPE SSE POPs: DPD, dual tunnels, fail-open |
| [srx-advpn](./skills/srx-advpn/SKILL.md) | 1.1.12 | ADVPN spoke-to-spoke shortcuts |
| [srx-autovpn-full-tunnel](./skills/srx-autovpn-full-tunnel/SKILL.md) | 1.2.9 | AutoVPN hub-and-spoke full-tunnel backhaul |
| [srx-ipsec-hub-spoke](./skills/srx-ipsec-hub-spoke/SKILL.md) | 1.0.11 | Static route-based IPsec hub-and-spoke |
| [srx-mpls-in-flow](./skills/srx-mpls-in-flow/SKILL.md) | 1.0.12 | MPLS L3VPN in flow mode (secure PE/CPE) |
| [srx-dynamic-ip-feed](./skills/srx-dynamic-ip-feed/SKILL.md) | 1.1.8 | Dynamic IP objects from HTTPS feeds |
| [srx-license-signature-maintenance](./skills/srx-license-signature-maintenance/SKILL.md) | 1.0.6 | AppID and IDP licensing and offline signature updates |
| [srx-syslog-logging](./skills/srx-syslog-logging/SKILL.md) | 1.1.10 | External syslog and SIEM delivery |

### Cross-vendor tooling

Vendor-neutral, driven off the parsed schema.

| Skill | Version | What it does |
|---|---|---|
| [firewall-best-practices-audit](./skills/firewall-best-practices-audit/SKILL.md) | 1.5.5 | Rulebase hygiene: any-any, shadowed rules, logging, hardening |
| [firewall-config-conversion](./skills/firewall-config-conversion/SKILL.md) | 1.1.8 | Migrate between vendors with a fidelity report (draft output, never production-ready) |
| [firewall-config-diff](./skills/firewall-config-diff/SKILL.md) | 1.1.5 | Compare two configs by meaning: drift, HA parity, migration checks |

### NGFW compliance playbooks

Map firewall config to controls, evidence and gaps. Review aids only — see the [compliance notice](#compliance-notice).

`ngfw-compliance` replaces the six per-framework skills (`pci-ngfw-compliance`, `hipaa-ngfw-compliance`, `cmmc-nist-800-171-ngfw-compliance`, `cis-controls-ngfw-compliance`, `iso27001-ngfw-compliance`, `soc2-ngfw-compliance`). The installer moves those out of existing installs into a backup folder on its next run and prints the command to install the new skill.

| Skill | Version | What it does |
|---|---|---|
| [ngfw-compliance](./skills/ngfw-compliance/SKILL.md) | 1.0.2 | PCI DSS v4.0.1, HIPAA Security Rule, CMMC Level 2 / NIST SP 800-171, CIS Controls v8/v8.1, ISO/IEC 27001:2022, SOC 2 Trust Services Criteria |
| [srx-disa-stig-compliance](./skills/srx-disa-stig-compliance/SKILL.md) | 1.0.6 | DISA STIG for Juniper SRX |

### Deployment on hypervisors

Install with `--family deployment`. Names follow `deploy-<what>-<where>`; the next installer run removes copies installed under the old names (such as `sd-onprem-proxmox-deploy`) and names the replacement.

| Skill | Version | What it does |
|---|---|---|
| [deploy-sd-onprem-proxmox](./skills/deploy-sd-onprem-proxmox/SKILL.md) | 1.2.11 | Juniper Security Director On-Prem on Proxmox VE |
| [deploy-clearpass-proxmox](./skills/deploy-clearpass-proxmox/SKILL.md) | 0.2.11 draft | HPE Aruba ClearPass Policy Manager 6.14 on Proxmox VE |
| [deploy-csrx-proxmox](./skills/deploy-csrx-proxmox/SKILL.md) | 0.1.9 draft | Juniper cSRX as a Docker workload on a Proxmox VE guest |
| [deploy-vsrx-kvm](./skills/deploy-vsrx-kvm/SKILL.md) | 0.1.6 draft | Juniper vSRX on generic Linux KVM and HPE hypervisor hosts |
| [deploy-srx-chassis-cluster-proxmox](./skills/deploy-srx-chassis-cluster-proxmox/SKILL.md) | 1.2.11 | Chassis cluster with nodes as Proxmox VE guests |

## Quality and Review

21 of the 36 packages have passed independent technical review. The exceptions are `parsing-opnsense-configs`, `parsing-sonicwall-configs`, `parsing-checkpoint-configs`, `parsing-firepower-configs`, `srx-syslog-logging`, `srx-cluster-to-mnha`, `srx-ips`, `srx-mnha-builder`, `srx-mnha-ipsec-builder`, `srx-inline-ipsec`, `srx-remote-access-ikev2`, `srx-sse-ipsec-link`, `deploy-clearpass-proxmox`, `deploy-csrx-proxmox`, and `deploy-vsrx-kvm`. Review rounds and live-device runs are in [QUALITY.md](./QUALITY.md).

These are research, operational and assessment-support skills, not certified products. Check their output against current vendor documentation, live device behavior and, for compliance work, a qualified assessor.

## More

- [Why these skills exist](./guides/why-these-skills-exist.md) — the four ways agents fail on firewalls
- [Installation and usage](./guides/installation-and-usage.md) — installer flags, examples, tips, conversion caveats, the intermediate schema, uninstall
- [CONTRIBUTING.md](./CONTRIBUTING.md) — skill format (follows the [agentskills.io](https://agentskills.io/specification) spec), versioning, checks

## License and Provenance

Original skill, playbook, script, and documentation text in this repository is
licensed under the [MIT License](LICENSE).

Parser improvements adopted from the fatcat/converter JavaScript parsers in v1.1.0 are itemized in [CHANGELOG.md](./CHANGELOG.md).

Some references are independently written “Inspired by” notes that identify Juniper,
Cisco, Fortinet, Palo Alto Networks, community, blog, or support material which
informed the work. They are concise original summaries, not bundled page copies or
upstream configurations. Linked third-party material remains under its owners' terms
and is not relicensed by this repository.

<!-- brand:trademark:start -->
**Trademark / affiliation disclaimer.** This repository is an independent, community-driven project. It is not affiliated with, endorsed by, sponsored by, or supported by Hewlett Packard Enterprise, Cisco, Palo Alto Networks, Fortinet, Check Point, SonicWall, the OPNsense project (Deciso), or Juniper Networks. "HPE", "Juniper", "Cisco", "Fortinet", "Palo Alto Networks", "SonicWall", and "Juniper SRX" are trademarks of their respective owners and are used here only to describe what this software interoperates with. Please direct support and licensing questions about those products to the respective vendors.
<!-- brand:trademark:end -->

## Contributing

Unless you explicitly state otherwise, contributions intentionally submitted for
inclusion in this repository are licensed under the MIT License.

See [CONTRIBUTORS.md](CONTRIBUTORS.md) for the list of maintainers and contributors.

---

<!-- brand:footer:start -->
<p align="center">
  <img src="docs/assets/mechub-mark.svg" width="28" alt=""><br>
  <sub><code>a mechub project</code><br>
  <a href="https://github.com/mechubsec">github.com/mechubsec</a></sub>
</p>
<!-- brand:footer:end -->
