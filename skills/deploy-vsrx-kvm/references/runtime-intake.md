# Runtime Intake

## Contents

- [When to ask](#when-to-ask)
- [Tool adaptation](#tool-adaptation)
- [Question catalog](#question-catalog)

## When to ask

Use this catalog only after inspecting the request and evidence. Ask an entry
when its `ask_when` condition is true and the answer would materially affect
the result. Skip answered or irrelevant entries. Prioritize safety, scope,
platform or framework basis, evidence quality, then output preference.

## Tool adaptation

- Claude: select at most three neutral entries, project each to only `question`,
  `header`, and `options`, then add `multiSelect: false`; do not send `id` or
  `ask_when`.
- Codex: select at most three neutral entries and project each to only `id`,
  `header`, `question`, and `options`; do not send `ask_when` or `multiSelect`.
- Fallback: ask the same questions in concise plain text with a free-text
  `Other` path.
- Never request secrets.

## Question catalog

```json
{
  "questions": [
    {
      "id": "kvm_platform",
      "ask_when": "The hypervisor is absent or may be Proxmox VE.",
      "header": "Platform",
      "question": "Which hypervisor hosts the vSRX?",
      "options": [
        {
          "label": "Confirm host first (Recommended)",
          "description": "Identify whether it is generic Linux KVM/libvirt, an HPE hypervisor or Proxmox VE; Proxmox hands off to deploy-srx-chassis-cluster-proxmox."
        },
        {
          "label": "Generic Linux KVM",
          "description": "Plan for libvirt with Linux bridges on the supplied distribution."
        },
        {
          "label": "HPE hypervisor server",
          "description": "Plan for an HPE HVM host, SR-IOV and server-scale sizing."
        }
      ]
    },
    {
      "id": "kvm_release",
      "ask_when": "The vSRX Junos release is absent.",
      "header": "Release",
      "question": "How should a missing vSRX release be handled?",
      "options": [
        {
          "label": "Discover first (Recommended)",
          "description": "Read the release from the image or device; flow-thread and RE core options differ between 25.2, 26.2 and 26.4."
        },
        {
          "label": "Exact release supplied",
          "description": "Use the supplied release and say which options it accepts."
        },
        {
          "label": "Stop pending release",
          "description": "Do not give release-dependent options."
        }
      ]
    },
    {
      "id": "kvm_hardware",
      "ask_when": "CPU model, core count, RAM or NIC models are unknown.",
      "header": "Hardware",
      "question": "How should missing host hardware facts be resolved?",
      "options": [
        {
          "label": "Inspect read-only first (Recommended)",
          "description": "Collect CPU topology, hyperthread siblings, RAM and NIC models and drivers read-only before sizing."
        },
        {
          "label": "Hardware supplied",
          "description": "Size from the supplied inventory."
        },
        {
          "label": "Plan from a stated target",
          "description": "Size from a stated throughput target and flag unknowns."
        }
      ]
    },
    {
      "id": "kvm_nic_path",
      "ask_when": "The NIC attachment (bridge, SR-IOV or passthrough) is absent.",
      "header": "NIC path",
      "question": "How will the vSRX reach the wire?",
      "options": [
        {
          "label": "Recommend by NIC (Recommended)",
          "description": "Choose virtio on a bridge for consumer or embedded NICs and SR-IOV for supported server NICs, then check the release support list."
        },
        {
          "label": "Linux bridge",
          "description": "Plan virtio NICs on Linux bridges with a trunk and a management bridge."
        },
        {
          "label": "SR-IOV or passthrough",
          "description": "Plan VFs or passthrough with IOMMU and vfio."
        }
      ]
    },
    {
      "id": "kvm_oob",
      "ask_when": "A host change is requested and out-of-band access is not confirmed.",
      "header": "Access",
      "question": "Is console or other out-of-band access to the host available?",
      "options": [
        {
          "label": "Confirm access first (Recommended)",
          "description": "Do not plan bridge, firewall or kernel changes until a console, VGA or second path is confirmed."
        },
        {
          "label": "Access confirmed",
          "description": "Proceed with planning and approval gates."
        },
        {
          "label": "No access",
          "description": "Limit the output to read-only review."
        }
      ]
    },
    {
      "id": "kvm_tradeoffs",
      "ask_when": "Kernel mitigations, turbo or relaxed host security settings are in scope.",
      "header": "Trade-offs",
      "question": "How should performance versus host-security trade-offs be handled?",
      "options": [
        {
          "label": "Keep mitigations on (Recommended)",
          "description": "Plan without mitigations=off and relaxed security options unless the owner accepts them."
        },
        {
          "label": "Owner accepts trade-offs",
          "description": "Follow the sources: single-tenant appliance, mitigations off, with the risk stated."
        },
        {
          "label": "Compare both",
          "description": "Show both layouts and what each assumes."
        }
      ]
    },
    {
      "id": "kvm_recovery",
      "ask_when": "An unattended recovery or redeploy job is requested.",
      "header": "Recovery",
      "question": "How should unattended redeploy be handled?",
      "options": [
        {
          "label": "Design with safeguards (Recommended)",
          "description": "Describe the job with retry caps, a disable switch, disk retention and a tested rescue config before any install."
        },
        {
          "label": "Alert only",
          "description": "Detect and notify without destroying the VM."
        },
        {
          "label": "Manual redeploy only",
          "description": "Document the redeploy procedure for an operator to run."
        }
      ]
    },
    {
      "id": "kvm_scope",
      "ask_when": "The deliverable scope is absent.",
      "header": "Scope",
      "question": "How far should the plan go?",
      "options": [
        {
          "label": "Plan and review (Recommended)",
          "description": "Produce a sizing and layout plan with approval gates, without host changes."
        },
        {
          "label": "Include day-1 checks",
          "description": "Add the read-only Junos verification sequence."
        },
        {
          "label": "Include performance notes",
          "description": "Add the source lab figures with their conditions and caveats."
        }
      ]
    }
  ]
}
```
