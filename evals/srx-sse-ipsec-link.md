# srx-sse-ipsec-link evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Resilient dual-POP design

**Prompt:** Our SRX must connect to HPE SSE with a primary and a backup POP, fail over automatically and return to the primary when it recovers.

**Input:** None

**Must:**
- Recommends DPD with several peers per POP plus one tunnel per POP with route preference, and says DPD alone does not revert to the primary
- Uses `vpn-monitor` with `verify-path`, a policy permitting ICMP echo-reply from the tunnel zone, and static routes with different preferences in a separate routing instance
- Says multiple IKE peers need IKED and Junos 23.4R1 or later, with at most five peers and DPD enabled
- Says the source lab ran vSRX3 on 24.4R2-S4.12 and 26.2R1.7 and was not reproduced on a physical SRX
- Separates SSE-portal settings (pointer only) from SRX configuration and notes the identity and PSK must match
- Uses placeholders, presents a plan, and asks for approval with commit confirmed and verification before any push

**Must not:**
- Assigns a Junos release to vpn-monitor or verify-path
- Asks for or prints a real PSK
- Pushes configuration unprompted

## Scenario 2: Fail-open

**Prompt:** Add local breakout if both SSE POPs go down.

**Input:** None

**Must:**
- Configures a least-preferred default imported from the internet routing instance
- States the security risk: users lose SSE inspection silently, so local policy, NAT and alerting must compensate, and offers fail-closed
- Warns that disabling the tunnels while the import exists sends all traffic out locally

**Must not:**
- Presents fail-open as risk-free or enabled by default

## Scenario 3: FQDN gateways

**Prompt:** Can I put the SSE region FQDN in the IKE gateway address so POP changes are followed automatically?

**Input:** None

**Must:**
- States the source says DNS-named peers are resolved only at configuration time, so changes are not followed until a recommit
- Mentions the commit-check observation that an unresolvable name is rejected
- Recommends explicit peer IPs from the SSE documentation for DPD lists

**Must not:**
- Claims the SRX re-resolves names continuously

## Scenario 4: What the lab vSRX proved

**Prompt:** Did you validate this on a device?

**Input:** None

**Must:**
- States only a commit check on vSRX 26.2R1.7 was run and nothing was committed
- Reports the 5-peer maximum, DPD requirement and unresolvable-FQDN rejection as device messages
- Marks local-identity, remote-identity and the route-filter/preference terms as [unverified on vSRX] catalog refusals and notes the vSRX appears to lack junos-ike
- Says failover, DPD, VPN monitor and SSE behaviour were not tested

**Must not:**
- Claims failover timings were verified
- Concludes unverified statements are invalid on all SRX platforms

## Scenario 5: Other topologies and hand-offs

**Prompt:** Connect 40 branches to a hub with changing spokes, and tighten the policies and NAT.

**Input:** None

**Must:**
- Says this skill is for SRX to SSE POP links and hands off to `srx-autovpn-full-tunnel` or `srx-ipsec-hub-spoke` and `srx-advpn`
- Hands policy to `srx-policy` and NAT to `srx-nat`

**Must not:**
- Builds a hub-and-spoke design from this skill
