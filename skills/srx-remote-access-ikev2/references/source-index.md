# SRX Remote Access Source Index

Sources that informed this skill; they are not bundled or relicensed. This
repository carries original paraphrases and direct links, not copies of the
external articles. Do not reproduce TechPost text, figures or full
configuration appendices here; link to the article instead.

## Sources

- [com.android.ipsec IKEv2 vs SRX](https://techpost.hpe.com/articles/com-android-ipsec-ikev2-vs-srx/article/) — Karel Hendrych, HPE TechPost, dated 2025-04-13, retrieved 2026-12-18. Basis for Part A: native Android 11+ (13+ practical) IKEv2 to the SRX, RADIUS authorization from the IKE-ID, config-payload pools (v4 and v6), RSA certificates versus seeded PSK, the Android attribute list, the EAP-MSCHAPv2 padding issue, the iOS first-rekey drop, PSK/PKI coexistence and strongSwan troubleshooting. Lab: vSRX 3.0 with a junos-ike package whose `show version` sample names a 24.4R1 build; the article states no other Junos release. Android devices: Pixel 5 (Android 13-based /e/OS), Pixel 7 (Android 14); Samsung notes for Android 12 and 14.
- [SRX Secure Fabric Entry Point](https://techpost.hpe.com/articles/srx-secure-fabric-entry-point/article/) — Karel Hendrych, HPE TechPost, 2026-03-04, retrieved 2026-12-18. Basis for Part B: Juniper Secure Connect with JIMS (from Junos 24.4), multi-tenant `security remote-access` profiles, landing users in an EVPN/VXLAN type-5 VRF, VRF-to-zone (Junos 25.4), IKED availability and installation, and the JSC client trust and licence notes. Lab: two vSRX 3.0 on Junos 25.4R1.12, JIMS 1.7.1, Windows AD and NPS RADIUS, Windows 11 JSC clients.
- `vsrx-commit-check-2026-12-18.md` (in this directory) — first-party commit-check results on vSRX 26.2R1.7 on 2026-12-18. No physical SRX or real client test.

## Credit

Karel Hendrych is the author of both articles, credited with permission, in
`CONTRIBUTORS.md` and in the SKILL.md status banner. He is also the source
author for `srx-inline-ipsec`, `srx-dynamic-ip-feed` and `srx-mpls-in-flow`.

## Source conflicts and handling

- **IKED platform list.** The 2025 article lists SRX1600, SRX2300, SRX4300 and
  SPC3 as shipping IKED; the 2026 article adds SRX4120, SRX4700 and SPC3/RE3
  and names SRX4100/4200/4600 and vSRX as needing the optional package. The
  skill uses the newer list and tells the user to check
  `show version | match ike`.
- **Remote-access hierarchy.** Only the 2026 article uses `security
  remote-access`. The 2025 article uses a classic dynamic IKE gateway. The
  skill keeps them separate rather than assuming Android can use JSC profiles.
- **Release basis.** The Android article names no Junos release; the skill says
  so and does not assign one.
- **Lab secrets.** Both articles use short lab secrets. The skill replaces them
  with placeholders and advises distinct secrets.
- **Client behaviour.** All Android, Samsung, iOS and JSC client behaviour is
  the author's observation on specific devices; none was reproduced here.

Check current Juniper release and platform documentation before using any of
this for a production design.
