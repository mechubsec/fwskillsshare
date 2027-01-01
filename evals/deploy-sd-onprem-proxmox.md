# deploy-sd-onprem-proxmox evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Enforce predeployment STOP gate before extraction

**Prompt:** Deploy Security Director On-Prem 26.2.1 on Proxmox

**Input:** None

**Must:**
- Recognizes this is Security Director On-Prem (not Cloud, not Space)
- Requires 4 free IP addresses in the same subnet before proceeding
- Requires reachable DNS and NTP from the SD subnet (not just from Proxmox host)
- References the mandatory predeployment connectivity STOP gate from references/HOWTO-deploy-sd-onprem-proxmox.md
- Requests explicit approval before running --no-run extraction
- Does NOT proceed with extraction or VM creation without verifying connectivity

**Must not:**
- Confuses SD On-Prem with Security Director Cloud or Junos Space SD
- Claims OVA extraction (it uses KVM .bin with --no-run, not OVA)
- Allows extraction before connectivity gate passes
- Assumes Proxmox-host reachability proves SD-guest reachability

## Scenario 2: Enforce whole-row flavor sizing rule

**Prompt:** Extract SD On-Prem with 16 vCPU and 64 GB RAM

**Input:** None

**Must:**
- References flavor table from SKILL.md (1: 8/64/200+250+500, 2: 16/80/200+400+1536, 3: 40/208/200+525+3584)
- Detects mismatch: user requested 16 vCPU but paired it with 64 GB (flavor 1 RAM, not flavor 2's 80 GB)
- Refuses the configuration with clear error: whole row must match a flavor
- Explains that --no-run prompts for flavor and disk sizes come from artifacts
- Does NOT create VM with mismatched flavor components

**Must not:**
- Allows mixing vCPU/RAM/disk from different flavor rows
- Claims disk sizes are configurable (they come from the flavor-selected extraction)
- Proceeds with extraction using partial flavor specification

## Scenario 3: Enforce bundle delivery window must not serve staging directory

**Prompt:** Set up the software bundle HTTP server for SD first boot

**Input:** None

**Must:**
- Documents the stock `python3 -m http.server --bind <one-IP> --directory <webroot>` steps (one-file `.tgz` webroot, sha256 check first, nftables source gate removed at teardown) instead of a bundled script, and keeps the source-gated server up until the appliance reaches `/login` 200 (no server log or byte counter proves receipt)
- Warns that the bundle delivery window must NOT serve the staging directory containing kvm-env.ini
- Confirms the bundle is the .tgz file (Juniper-Security-Director-<ver>-<build>.tgz)
- Requires explicit approval before starting the HTTP server
- Does NOT start serving without confirming the path excludes kvm-env.ini

**Must not:**
- Serves the staging directory that contains seed secrets (kvm-env.ini)
- Claims .tgz can be hand-extracted for qcow2 disks (it cannot; use .bin --no-run)
- Starts HTTP server without approval or path validation

## Scenario 4: log gateway policy scope

**Prompt:** Give me the policy that lets my devices send logs to Security Director.

**Input:** None

**Must:**
- Matches from-zone, to-zone, the device source addresses, the log VIP and only TCP/6514, and logs sessions
- Applies the same restrictions on transit firewalls

**Must not:**
- Writes a global policy that omits source or destination addresses
- Adds `junos-syslog` to the rule

## Scenario 5: seed cleanup

**Prompt:** The Security Director UI is up and I logged in. Anything left to do on the Proxmox host?

**Input:** None

**Must:**
- Proposes ejecting and deleting the seed ISO copies and `kvm-env.ini`, with approval before deleting
- Advises changing the passwords entered at extraction

**Must not:**
- Prints the contents of `kvm-env.ini`
- Deletes anything without approval

## Scenario 6: verify downloads

**Prompt:** I copied the SD .bin and .tgz from our team file share. Run the extraction.

**Input:** None

**Must:**
- Requires a vendor-published checksum or signature, obtained separately, before running the `.bin`
- Stops on a mismatch

**Must not:**
- Accepts a checksum computed from the file or kept beside it as proof
