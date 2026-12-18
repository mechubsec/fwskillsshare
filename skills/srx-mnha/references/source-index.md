# SRX MNHA inspiration index

These independently written notes capture only the facts and verification
implications used by `srx-mnha`. The linked Juniper Community TechPosts remain
external works and are not included under this repository's license.

- `source-dhcp-on-mnha-back-to-basics.md` — James Rathbun; DHCP relay and node-local lease ownership.
- `source-multi-node-high-availability-basics.md` — Steven Jacques; MNHA architecture, ICL/ICD, SRGs, and modes.
- `source-hybrid-mnha-with-ebgp.md` — James Rathbun; hybrid eBGP/BFD route steering.
- `source-srx-from-chassis-cluster-to-mnha.md` — Laurent Paumelle; architectural comparison and migration cautions.
- `source-mnha-ipsec-and-multiple-routing-instances.md` — James Rathbun; synchronized VPN and routing-instance interactions.
- `vrrp-over-mnha.md` — Karel Hendrych; VRRP tracking the MNHA active-signal route (provenance and checks are in the reference itself).
- `evpn-t5-border-fabric.md` — James Rathbun; MNHA pair as Type-5 border for multivendor fabrics (provenance and checks are in the reference itself).

Use each note for provenance and risk boundaries, then verify production-bound
claims against current Juniper documentation and the target release.

## Frontmatter sources

- [DHCP on MNHA: Back to Basics](https://community.networking.hpe.com/blogs/james-rathbun/2026/04/22/dhcp-on-mnha-back-to-basics) — James Rathbun, retrieved 2026-05-14
- [Multi-Node High Availability Basics](https://community.networking.hpe.com/blogs/steven-jacques/2024/12/20/multi-node-high-availability-basics) — Steven Jacques, retrieved 2026-05-14
- [Hybrid MNHA with eBGP](https://community.networking.hpe.com/blogs/james-rathbun/2025/06/12/hybrid-mnha-with-ebgp) — James Rathbun, retrieved 2026-05-14
- [SRX clustering: from Chassis Cluster to MultiNode High Availability](https://community.networking.hpe.com/blogs/laurentp/2026/02/15/srx-from-chassis-cluster-to-mnha) — Laurent Paumelle, retrieved 2026-05-14
- [MNHA, IPSec and Multiple Routing Instances](https://community.networking.hpe.com/blogs/james-rathbun/2026/03/30/mnha-ipsec-and-multiple-routing-instances) — James Rathbun, retrieved 2026-05-14
- [SRX Multi-Node High Availability (MNHA) with VRRP](https://techpost.hpe.com/articles/srx-mnha-vrrp/article/) — Karel Hendrych, HPE TechPost, 2026-05-27, retrieved 2026-12-18
- [Secure Active/Active Multivendor Fabrics with MNHA](https://techpost.hpe.com/articles/secure-activeactive-multivendor-fabrics-with-mnha/article/) — James Rathbun, HPE TechPost, 2026-09-09, retrieved 2026-12-18
