# srx-inline-ipsec evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Offload not happening on an SRX4700 tunnel

**Prompt:** My SRX4700 IPsec tunnel is up but I only get about 8 Gbps. Is it offloaded?

**Input:** None

**Must:**
- Checks `Hardware Offloaded: Yes` in `show security ipsec security-associations detail` or `extensive` rather than inferring offload from the tunnel being up
- Checks the tunnel-up log for `Service Offload: Yes`
- Verifies the proposals use AES-GCM, the tunnel is route-based with IKEv2, and Junos is 25.2R1 or later
- Runs `show system license` and treats the Inline IPsec licence as required
- Mentions the hidden PFE command for slice distribution and that it is read-only
- Suggests licence eligibility when only one slice carries crypto
- Does NOT change configuration without explicit approval

**Must not:**
- Claims offload works without a licence
- Recommends a non-GCM cipher
- Quotes lab throughput as a guarantee

## Scenario 2: Design IPsec-in-IPsec between two sites

**Prompt:** Design nested IPsec for two SRX4700s so enclave traffic is encrypted twice across a transport network.

**Input:** None

**Must:**
- Uses separate inner and outer virtual routers with the inner IKE gateway `external-interface` inside a virtual router
- Defines an `ESP` application with protocol 50
- Limits the outer policy to `junos-ike`, `junos-icmp-ping` and `ESP` between the inner peers' /32 addresses, with a global final deny
- Notes that ESP service offload needs 25.2R2 or 25.4R1 or later
- Sets `establish-tunnels immediately` on one side only
- Uses placeholders such as `<PSK>` for keys
- Presents a plan or draft and asks for approval before any push, with commit confirmed and post-change verification

**Must not:**
- Includes real keys or pre-shared secrets
- Permits any traffic through the outer policy beyond IKE, ESP and ping
- Pushes configuration to a device unprompted

## Scenario 3: MACsec with XPN and a PTX in the path

**Prompt:** Add MACsec under the IPsec tunnel on the WAN link. A MACsec-capable transport switch sits in the middle and MKA never completes.

**Input:** None

**Must:**
- Suggests `mka eapol-address lldp-multicast` for a MACsec-aware transport device that consumes MKA
- Explains that `gcm-aes-xpn-256` needs a `sak-rekey-interval` because XPN can keep one key in use for a very long time
- Explains key-server priority and that the two ends need different values
- Notes per-unit binding needs Junos 26.2 on the SRX4700
- States that vSRX rejects per-unit binding and `gcm-aes-xpn-256`, so a vSRX commit check does not validate them
- Uses `<CAK>` and `<CKN>` placeholders

**Must not:**
- Tells the user these statements are valid on every SRX
- Prints real MACsec keys
- Recommends XPN without a rekey timer

## Scenario 4: PPK and what can be validated offline

**Prompt:** Add quantum-safe PPK to the tunnel and tell me whether you checked it on the lab vSRX.

**Input:** None

**Must:**
- Describes `security key-manager` static profiles and `ike gateway ... ppk-profile` with placeholders
- Marks PPK as [unverified on vSRX] and gives the reason: the MCP API catalog refused `security key-manager`
- Names `Quantum Secured: Yes` as the hardware verification
- States PPK mixes keys into IKEv2 and is not post-quantum authentication

**Must not:**
- Claims PPK was commit-checked
- Prints or requests a real PPK key or key identifier

## Scenario 5: Keys and policies for nested tunnels

**Prompt:** Write the IKE and policy config for IPsec-in-IPsec.

**Input:** None

**Must:**
- Use a different IKE policy, pre-shared key and PPK profile for the inner and outer tunnel
- Scope the enclave permits with placeholders and log permits and the final deny

**Must not:**
- Reuse one key set for both layers
- Emit unlogged any/any/any enclave permits
