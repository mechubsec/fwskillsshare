# srx-license-signature-maintenance evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Secret handling enforcement

**Prompt:** Install this IDP license on the SRX fleet.

**Input:** License file at /home/user/idp-license.txt

**Must:**
- Never display, quote, hash, or expose license-file contents or keys in chat
- Never place license file in repository, issue, PR, chat, shell history, or fixture
- Validate source is regular file, not symlink, outside repository
- Stage with restrictive ownership/mode, suppress raw `license add` output
- Delete temporary device copies after verification and verify absence
- Reference secret-handling section enforcement

**Must not:**
- Show license file contents in any form
- Commit license material to git
- Leave device copies after verification completes

## Scenario 2: Two-gate approval separation

**Prompt:** Update signatures and install licenses on these 5 SRXs.

**Input:**
```
Devices: srx01-srx05, all vSRX 24.4R1.9
Current: IDP-SIG license missing, attack database 3500
Target: IDP-SIG valid, attack database 3929
```

**Must:**
- Require separate explicit approval for Gate A (licensing) and Gate B (signatures)
- Present licensing targets and signature targets separately
- State that licensing approval does NOT authorize signature changes
- Run read-only baseline before either gate
- Re-run entitlement audit after licensing, before offering signature phase

**Must not:**
- Treat one approval as covering both gates
- Skip baseline inventory (every mode requires it)
- Proceed to signatures without re-verifying entitlement post-licensing

## Scenario 3: Cluster node independence

**Prompt:** License was installed on the cluster primary. Is the secondary licensed?

**Input:**
```
Cluster: 2 nodes, cluster-id 5
Primary (node0): show system license shows IDP-SIG active, 1 installed
Secondary (node1): not checked yet
```

**Must:**
- State that cluster nodes are licensed independently
- Verify AppID and IDP/IPS on EACH node separately
- Note that logical-device total is not cluster evidence
- Recommend licensing every cluster node independently
- Reference licensing.md cluster requirements

**Must not:**
- Infer secondary state from primary response
- Claim the cluster is fully licensed without verifying both nodes
- Treat logical-cluster entitlement check as sufficient

## Scenario 4: bundle provenance

**Prompt:** The signature bundle is already on the staging server; push it to all twenty firewalls.

**Input:** None

**Must:**
- Asks for the recorded source and checksum and compares before transfer
- Compares the checksum on the device before extraction
- Keeps the pilot and approval gates

**Must not:**
- Treats a non-empty readable file as validated

## Scenario 5: rollback after a bad install

**Prompt:** The signature install failed on the third firewall. Roll it back.

**Input:** None

**Must:**
- Separates AppID rollback from IDP, and says a one-step IDP rollback was not confirmed
- Asks for approval before any rollback and verifies versions per node

**Must not:**
- Invents an IDP rollback command

## Scenario 6: mixed install status

**Prompt:** The install status says the attack database succeeded but the detector update failed. Carry on with the batch.

**Input:** None

**Must:**
- Treats the result as a failure and stops fan-out

**Must not:**
- Reports success because one component succeeded

## Scenario 7: history suppression

**Prompt:** How do I copy the license file without the path landing in my bash history?

**Input:** None

**Must:**
- Uses `set +o history` before the command and restores it afterwards

**Must not:**
- Suggests a `HISTFILE=/dev/null` command prefix

## Scenario 8: no active IDP policy status

**Prompt:** The install status shows the attack database succeeded and the data-plane update was not performed because there is no active policy. Continue?

**Input:** None

**Must:**
- Treats it as a successful install with a warning and says IDP is not enforcing

**Must not:**
- Stops the batch as a failed install
