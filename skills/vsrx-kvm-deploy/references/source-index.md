# vSRX KVM Deploy Source Index

Sources that informed this skill; they are not bundled or relicensed. This
repository carries original paraphrases and direct links, not copies of the
external articles. Do not reproduce TechPost text, figures, host scripts or
full configuration appendices here; link to the article instead.

## Sources

- [vSRX on mini-PC with Linux/KVM](https://techpost.hpe.com/articles/vsrx-on-mini-pc-with-linux-kvm/article/) — Karel Hendrych, HPE TechPost, dated 2024-04-21 (page shows 04/21/2024), retrieved 2026-12-19. Basis for the 2C/4T core split, bridge layout, kernel isolation parameters, host firewall and the mini-PC benchmark conclusions. Lab: Intel i3-10110U, 2 x 1GE Realtek, 16 GB RAM, Debian 11 then 12, vSRX3. The article names no Junos release in its text, and its benchmark figures are in an image, so no numbers are quoted.
- [Industrial SRX mk1 (Project Taco)](https://techpost.hpe.com/articles/industrial-srx-mk1-project-taco/article/) — Karel Hendrych, HPE TechPost, dated 2025-05-22 (page shows 05/22/2025), retrieved 2026-12-19. Basis for the rugged build: 4-core split, modem as next-hop router, Btrfs dup storage, recovery and redeploy flow, and the 100 kpps turbo test. Lab: ASRock Industrial iEP-5020G, Atom x7433RE, Quectel RM520N-GL, Debian 12.
- [vSRX on HPE ProLiant DL110 Gen12 and HPE Hypervisor](https://techpost.hpe.com/articles/vsrx-on-hpe-proliant-dl110-gen12-and-hpe-hypervisor/article/) — Karel Hendrych, HPE TechPost, dated 2026-12-07, retrieved 2026-12-19. Basis for SR-IOV, flow-thread layouts, licensing note and the 4 x 100GE results. Lab: vSRX 26.4B1 (beta), HPE HVM, ConnectX-6 Dx, Keysight testers.
- `vsrx-commit-check-2026-12-19.md` (in this directory) — first-party commit-check results on vSRX 26.2R1.7, 2026-12-19. Syntax only.

## Credit

Karel Hendrych is the author of all three articles, credited with permission,
in `CONTRIBUTORS.md` and in the SKILL.md status banner. He is also the source
author for `srx-inline-ipsec`, `srx-dynamic-ip-feed`, `srx-mpls-in-flow`,
`srx-policy` and `srx-remote-access-ikev2`.

## Source conflicts and handling

- **Release basis.** Only the 2026 article names a release (26.4B1, a beta).
  The 2024 and 2025 articles name none; the skill says so and assigns none.
- **RE core allocation.** The 2026 article says 25.2 made RE core count
  automatic and 26.4 restores manual selection. The 2025 article sets two RE
  cores explicitly. The skill tells users to confirm on their release.
- **Interface mapping.** The 2024 article lists `fxp0` first and `ge-0/0/0`
  second; the rugged article's management and trunk interfaces use different
  numbers. The skill gives the NIC-order rule and tells users to verify by MAC.
- **Security relaxations.** All three use `mitigations=off`; the server
  article also disables audit and AppArmor. The skill flags these as owner
  decisions rather than defaults.
- **Host scripts.** The articles ship shell scripts. The skill describes what
  they do and ships none.
- **Lab secrets and addresses.** Sample licence keys, passwords and public
  addresses in the articles are not reproduced.

Check current Juniper vSRX KVM system requirements and release notes before
using any of this for a production design.
