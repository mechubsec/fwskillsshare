# SRX SSE IPsec Link Source Index

Sources that informed this skill; they are not bundled or relicensed. This
repository carries original paraphrases and direct links, not copies of the
external article. Do not reproduce TechPost text, figures, the full
configuration appendix or the Jinja template here; link to the article.

## Sources

- [HPE SRX-SSE Link](https://techpost.hpe.com/articles/hpe-srx-sse-link/article/) — Karel Hendrych, HPE TechPost, dated 2026-09-01, retrieved 2026-12-19. Basis for the whole skill: resilient IPsec from an SRX to HPE SSE POPs, the three resilience designs, DPD-based multi-peer gateways (IKED, Junos 23.4R1 and later, up to 5 peers), dual tunnels with route preference and `vpn-monitor verify-path`, fail-open through an imported default route, the failover and revert tests, and the Security Director template notes. Lab: IKED-enabled vSRX3 on Junos 24.4R2-S4.12, also 26.2R1.7; the article does not state a physical SRX test.
- `vsrx-commit-check-2026-12-19.md` (in this directory) — first-party commit-check results on vSRX 26.2R1.7 on 2026-12-19. No physical SRX and no live SSE tenant.

Documents the article links to (not reviewed by this skill): the SSE global
infrastructure, IPsec tunnel configuration and region-specific FQDN pages on
docs.axissecurity.com, and Juniper's APBR page.

## Credit

Karel Hendrych is the author of the article, credited with permission, in
`CONTRIBUTORS.md` and in the SKILL.md status banner. He is also the source
author for `srx-inline-ipsec`, `srx-dynamic-ip-feed`, `srx-mpls-in-flow`,
`srx-policy` and `srx-remote-access-ikev2`.

## Source conflicts and handling

- **DNS timing.** The article says DNS-named peers are resolved only at
  configuration time. The skill reports that as stated and adds our
  commit-check observation that an unresolvable name is rejected.
- **Release basis.** Only the 23.4R1 multi-peer claim and the lab releases are
  stated; no release is assigned to `vpn-monitor`, `verify-path` or the
  routing statements.
- **Algorithms.** The article ran AES-256-GCM and group 20, while the SSE
  documentation it cites suggests AES-CBC and group 14. The skill treats the
  SSE documentation as the supported baseline.
- **Appendix typo.** The appendix configuration contains `archive sze`
  against `archive size` in the main text; the skill uses `size`.
- **Lab values.** The article uses its lab addresses and a sample identity;
  the skill replaces them with documentation ranges and placeholders.
- **Behaviour.** Timings, logs and SSE portal behaviour are the author's
  observations; none was reproduced here.

Check current Juniper and HPE SSE documentation before using any of this for
a production design.
