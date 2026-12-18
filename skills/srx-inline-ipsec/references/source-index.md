# SRX Inline IPsec Source Index

Sources that informed this skill; they are not bundled or relicensed. This
repository carries original paraphrases and direct links, not copies of the
external articles. Do not reproduce TechPost text, figures or full
configuration appendices here; link to the article instead.

## Sources

- [SRX IPsec-in-IPsec](https://techpost.hpe.com/articles/srx-ipsec-in-ipsec/article/) — Karel Hendrych and Mark Barrett, HPE TechPost, 2026-12-18, retrieved 2026-12-18. Basis for the nested-tunnel design, ESP service offload (25.2R2 and 25.4R1), IPsec over MACsec on Junos 26.2, the licensing tiers and the verification commands. Lab release 26.2R1-S2.3.
- [SRX4700 100Gbps Full Duplex IPsec tunnel](https://techpost.hpe.com/articles/srx4700-100gbps-full-duplex-ipsec-tunnel/article/) — Karel Hendrych (Mark Barrett acknowledged), HPE TechPost, 2025-11-05, retrieved 2026-12-18. Basis for the single-tunnel inline IPsec configuration pattern (Junos 25.2R1), PPK use and the offload checks.
- `vsrx-commit-check-2026-12-18.md` (in this directory) — first-party commit-check results on vSRX 26.2R1.7 on 2026-12-18. No SRX4700 hardware test.

## Credit

Karel Hendrych is the author of both articles, and Mark Barrett co-authored the
IPsec-in-IPsec article. Both are credited with permission, in `CONTRIBUTORS.md`
and in the SKILL.md status banner. Karel Hendrych is also the source author for
`srx-dynamic-ip-feed` and `srx-mpls-in-flow`.

## Source conflicts and handling

- **Licensing.** The single-tunnel article does not mention a licence; the
  IPsec-in-IPsec article says Inline IPsec is strictly enforced (250 or 500 Gbps
  tiers, tied to 700 or 1,400 SOF capacity). The skill treats the licence as
  required.
- **MACsec binding syntax.** The IPsec-in-IPsec article shows the per-unit
  binding in two places with different hierarchies. The skill uses
  `security macsec interfaces <if> unit <unit> connectivity-association`, the
  form that matches the article's own per-device difference listing and the
  vSRX rejection record. Verify on the target release.
- **Hidden PFE command.** `show jnh security ipsec sadb table` is described by
  the source as hidden. Behaviour may change between releases.

Check current Juniper release and platform documentation before using any of
this for a production design.
