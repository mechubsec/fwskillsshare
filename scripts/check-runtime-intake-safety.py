#!/usr/bin/env python3
"""Check runtime-intake plan/package equality and semantic safety regressions."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib.util
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = (
    ROOT
    / "docs"
    / "superpowers"
    / "plans"
    / "2026-07-24-runtime-intake-questions.md"
)
SKILLS_DIR = ROOT / "skills"
APPENDIX_MARKER = "## Appendix A: Exact question catalogs"
PLAN_SECTION_LOOKALIKE_RE = re.compile(
    r"^(?P<heading> {0,3}###[ \t]+A\.[^\r\n]*)\r?$",
    re.MULTILINE,
)
PLAN_SECTION_IDENTITY_RE = re.compile(
    r"^ {0,3}###[ \t]+A\.(?P<number>\d+)[ \t]+"
    r"`(?P<skill>[^`\r\n]+)`"
)
PLAN_SECTION_RE = re.compile(
    r"^### A\.(?P<number>\d+) `(?P<skill>[^`\r\n]+)`\r?$",
    re.MULTILINE,
)
PLAN_ROW_RE = re.compile(
    r"^(?:- )?`(?P<id>[a-z][a-z0-9_]*)`; ",
    re.MULTILINE,
)
PLAN_ROW_CONTENT_RE = re.compile(
    r"header `(?P<header>[^`]+)`; "
    r"ask when (?P<ask_when>.*?); "
    r"question `(?P<question>[^`]+)`; "
    r"options: (?P<options>.*)\."
)
PLAN_OPTION_RE = re.compile(
    r"`(?P<label>[^`]+)` — (?P<description>.*?)"
    r"(?=; `[^`]+` — |\Z)"
)
EXPECTED_SKILLS = (
    "firewall-best-practices-audit",
    "firewall-config-conversion",
    "firewall-config-diff",
    "ngfw-compliance",
    "parsing-cisco-configs",
    "parsing-fortinet-configs",
    "parsing-palo-configs",
    "parsing-srx-configs",
    "deploy-sd-onprem-proxmox",
    "srx-advpn",
    "srx-autovpn-full-tunnel",
    "deploy-srx-chassis-cluster-proxmox",
    "srx-disa-stig-compliance",
    "srx-dynamic-ip-feed",
    "srx-initial-setup",
    "srx-ipsec-hub-spoke",
    "srx-license-signature-maintenance",
    "srx-mnha",
    "srx-mpls-in-flow",
    "srx-nat",
    "srx-policy",
    "srx-syslog-logging",
)
STRUCTURAL_VALIDATOR_PATH = ROOT / "scripts" / "check-runtime-intake.py"
STRUCTURAL_SPEC = importlib.util.spec_from_file_location(
    "runtime_intake_structural_for_safety",
    STRUCTURAL_VALIDATOR_PATH,
)
if STRUCTURAL_SPEC is None or STRUCTURAL_SPEC.loader is None:
    raise RuntimeError(f"cannot import validator from {STRUCTURAL_VALIDATOR_PATH}")
STRUCTURAL_VALIDATOR = importlib.util.module_from_spec(STRUCTURAL_SPEC)
STRUCTURAL_SPEC.loader.exec_module(STRUCTURAL_VALIDATOR)
EXPECTED_CATALOG_SHA256 = {
    "firewall-best-practices-audit":
        "058e2866ad8aa6189084615ec87dd2fa339bbf61eb30e7b5b87fe481bfb80e64",
    "firewall-config-conversion":
        "a1f7e7f944013530edc2ba39a2e793226d11ded129b576f43d80e25718d6b33b",
    "firewall-config-diff":
        "3b80ffa9d28736ced888b50e187d3a33d64729b74d85aba5896cbc70ae0ef560",
    "ngfw-compliance":
        "a16d8d3d823cd26d436fd3b88b2e342601f85a7881d965c2ddb58fbd10c16dc5",
    "parsing-cisco-configs":
        "35cf017fe80deb5ded5f55650848d4c0bbd2a98c1ecdcffaea4e83cf9ea24ead",
    "parsing-fortinet-configs":
        "ce7b8f2984a1e41ecf6d8d49251c4c720a6903ff2a80a6d173d550917b0ee549",
    "parsing-palo-configs":
        "d1803d5257c303a739d497f3cb395f960cb9f9f642844db97ef38ccb599b2cb1",
    "parsing-srx-configs":
        "4e9e76b0be58716039c92b2d0897ec249660b1d60d20ecff3273c312face5fd2",
    "deploy-sd-onprem-proxmox":
        "8bb5379c013fbc560bc2069f5a5a332541c189436ab8a704f4bc3859ee658bf9",
    "srx-advpn":
        "a5e9c9dc1be96a5b7700ba280d6bdcf199b6cbc6e6a106f4d7613b2b95b310e3",
    "srx-autovpn-full-tunnel":
        "8347ee64559f60ffb2ff5f041815faed1398eccc7680c1392c221f1df828e7ba",
    "deploy-srx-chassis-cluster-proxmox":
        "abf3c15a321da6b6af657c21089badd5ec41584dc4b8c17b4a9356411eac754b",
    "srx-disa-stig-compliance":
        "15b527bbd63e473383eaa061903158ee254a8dbc4531f8f5e06a2a595608ac9f",
    "srx-dynamic-ip-feed":
        "ea5a19c8933eadfc94dd1c9daf9880082ed32f04012bc006ef158ad518791d13",
    "srx-initial-setup":
        "4964afbb6cea786714712c19914f902786eff13374078be7d7c5422f8a61ce1b",
    "srx-ipsec-hub-spoke":
        "e1f9c59cd39aeef8346ca558b968c9d12348691bd09fb2601dfbfe1121eb3080",
    "srx-license-signature-maintenance":
        "274557081f1c8d0230188439e11092341acbdca4793ef0f6c57a88a145fdf2f5",
    "srx-mnha":
        "dac227adff8b20d8f98dcc7456c0c591d542851ae8fdafdb5a9a654f2ced68ee",
    "srx-mpls-in-flow":
        "528ce7a884e9c1d98421afdf75e096a8dd5c44c6fb97b675aad1cceff60b44dd",
    "srx-nat":
        "b656fabb08f40dcbb609cc04f549dc7682a7ce527bd5b9858d7f085fef5b1601",
    "srx-policy":
        "1172cdc0d1f9b0dbdd9e4a1dd3df5fcfc5030272ef6aa71ccbd076855a361c7a",
    "srx-syslog-logging": (
        "606a6fcc5ec17e4db299c95483947af2239c1e7e2ea2399372bb5ce97612e17d"
    ),
}

# Appendix A intentionally uses compact "ask when ..." fragments for these
# rows while their exact serialized catalog sentences include the article.
PLAN_ASK_WHEN_THE_IDS = {
    ("firewall-best-practices-audit", "audit_goal"),
    ("firewall-best-practices-audit", "audit_evidence"),
    ("firewall-best-practices-audit", "audit_context"),
    ("firewall-best-practices-audit", "audit_depth"),
    ("firewall-best-practices-audit", "audit_remed"),
    ("parsing-cisco-configs", "cisco_goal"),
    ("parsing-cisco-configs", "cisco_scope"),
    ("parsing-fortinet-configs", "forti_goal"),
    ("parsing-palo-configs", "palo_goal"),
    ("parsing-srx-configs", "srxp_goal"),
    ("ngfw-compliance", "pci_stage"),
    ("ngfw-compliance", "pci_output"),
    ("deploy-sd-onprem-proxmox", "sd_stage"),
    ("deploy-sd-onprem-proxmox", "sd_release"),
    ("deploy-sd-onprem-proxmox", "sd_size"),
    ("deploy-sd-onprem-proxmox", "sd_transfer"),
    ("srx-autovpn-full-tunnel", "autovpn_task"),
    ("srx-dynamic-ip-feed", "dif_task"),
    ("srx-ipsec-hub-spoke", "hsvpn_task"),
    ("srx-license-signature-maintenance", "lsm_mode"),
    ("srx-license-signature-maintenance", "lsm_scope"),
    ("srx-license-signature-maintenance", "lsm_report"),
    ("srx-ipsec-hub-spoke", "hsvpn_release"),
    ("srx-mnha", "mnha_task"),
    ("srx-mpls-in-flow", "mpls_task"),
    ("srx-mpls-in-flow", "mpls_release"),
    ("srx-mpls-in-flow", "mpls_family"),
    ("srx-mpls-in-flow", "mpls_vrf"),
    ("srx-mpls-in-flow", "mpls_policy"),
    ("srx-nat", "nat_task"),
    ("srx-nat", "nat_release"),
    ("srx-nat", "nat_family"),
    ("srx-nat", "nat_tuple"),
    ("srx-policy", "policy_task"),
    ("srx-policy", "policy_release"),
    ("srx-policy", "policy_model"),
    ("srx-policy", "policy_flow"),
}

# Final-review regression inventory. Each key is an independently unsafe
# recommended default, and each value is the exact safe first label.
SAFE_FIRST_LABELS = {
    ("deploy-srx-chassis-cluster-proxmox", "cc_change_authority"):
        "Read-only assessment (Recommended)",
    ("deploy-srx-chassis-cluster-proxmox", "cc_task"):
        "Assess before building (Recommended)",
    ("deploy-srx-chassis-cluster-proxmox", "cc_fabric_segment"):
        "Inspect the host first (Recommended)",
    ("deploy-srx-chassis-cluster-proxmox", "cc_nic_layout"):
        "Inspect the guests first (Recommended)",
    ("deploy-srx-chassis-cluster-proxmox", "cc_cluster_id"):
        "Enumerate existing clusters first (Recommended)",
    ("ngfw-compliance", "cis_version"):
        "Confirm version first (Recommended)",
    ("ngfw-compliance", "cis_scope"):
        "Inventory estate first (Recommended)",
    ("ngfw-compliance", "cis_evidence"):
        "Inventory evidence (Recommended)",
    ("ngfw-compliance", "cmmc_basis"):
        "Confirm framework first (Recommended)",
    ("ngfw-compliance", "cmmc_overlay"):
        "Inventory overlays first (Recommended)",
    ("ngfw-compliance", "cmmc_assets"):
        "Inventory assets first (Recommended)",
    ("ngfw-compliance", "cmmc_boundary"):
        "Map boundary first (Recommended)",
    ("ngfw-compliance", "cmmc_evidence"):
        "Inventory evidence (Recommended)",
    ("firewall-best-practices-audit", "audit_evidence"):
        "Inventory evidence (Recommended)",
    ("firewall-config-conversion", "convert_release"):
        "Discover first (Recommended)",
    ("firewall-config-conversion", "convert_base"):
        "Inspect target first (Recommended)",
    ("firewall-config-diff", "diff_direction"):
        "Establish baseline first (Recommended)",
    ("firewall-config-diff", "diff_ignore"):
        "Stop pending allowlist (Recommended)",
    ("ngfw-compliance", "hipaa_role"):
        "Confirm responsibility (Recommended)",
    ("ngfw-compliance", "hipaa_scope"):
        "Map ePHI scope (Recommended)",
    ("ngfw-compliance", "hipaa_vendor"):
        "Inventory paths first (Recommended)",
    ("ngfw-compliance", "hipaa_evidence"):
        "Inventory evidence (Recommended)",
    ("ngfw-compliance", "iso_scope"):
        "Map ISMS scope (Recommended)",
    ("ngfw-compliance", "iso_soa"):
        "Inventory SoA first (Recommended)",
    ("ngfw-compliance", "iso_basis"):
        "Confirm basis first (Recommended)",
    ("ngfw-compliance", "iso_period"):
        "Confirm period first (Recommended)",
    ("parsing-cisco-configs", "cisco_goal"):
        "Confirm depth first (Recommended)",
    ("parsing-cisco-configs", "cisco_coverage"):
        "Verify first (Recommended)",
    ("parsing-fortinet-configs", "forti_goal"):
        "Confirm depth first (Recommended)",
    ("parsing-fortinet-configs", "forti_coverage"):
        "Verify first (Recommended)",
    ("parsing-palo-configs", "palo_goal"):
        "Confirm depth first (Recommended)",
    ("parsing-palo-configs", "palo_coverage"):
        "Verify first (Recommended)",
    ("parsing-srx-configs", "srxp_goal"):
        "Confirm depth first (Recommended)",
    ("parsing-srx-configs", "srxp_coverage"):
        "Verify first (Recommended)",
    ("ngfw-compliance", "ngfw_framework"):
        "Confirm framework first (Recommended)",
    ("ngfw-compliance", "pci_version"):
        "Confirm version first (Recommended)",
    ("ngfw-compliance", "pci_overlay"):
        "Inventory overlays first (Recommended)",
    ("ngfw-compliance", "pci_scope"):
        "Map CDE scope (Recommended)",
    ("ngfw-compliance", "pci_segment"):
        "Verify segmentation (Recommended)",
    ("ngfw-compliance", "pci_evidence"):
        "Inventory evidence (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_release"):
        "Discover first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_media"):
        "Verify media first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_proxmox"):
        "Inspect state first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_network"):
        "Map network first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_services"):
        "Verify services first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_transfer"):
        "Confirm method first (Recommended)",
    ("ngfw-compliance", "soc2_period"):
        "Confirm period first (Recommended)",
    ("ngfw-compliance", "soc2_system"):
        "Map system first (Recommended)",
    ("ngfw-compliance", "soc2_vendor"):
        "Inventory vendors first (Recommended)",
    ("srx-advpn", "advpn_release"):
        "Discover first (Recommended)",
    ("srx-advpn", "advpn_topo"):
        "Map topology first (Recommended)",
    ("srx-advpn", "advpn_auth"):
        "Inventory authentication (Recommended)",
    ("srx-advpn", "advpn_evidence"):
        "Inventory evidence (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_release"):
        "Discover first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_auth"):
        "Confirm auth first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_lans"):
        "Map LANs first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_nat"):
        "Trace NAT first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_route"):
        "Inspect routes first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_evidence"):
        "Inventory evidence (Recommended)",
    ("srx-disa-stig-compliance", "stig_source"):
        "Confirm release first (Recommended)",
    ("srx-disa-stig-compliance", "stig_profile"):
        "Inventory roles first (Recommended)",
    ("srx-disa-stig-compliance", "stig_scope"):
        "Map scope first (Recommended)",
    ("srx-disa-stig-compliance", "stig_evidence"):
        "Inventory evidence (Recommended)",
    ("srx-license-signature-maintenance", "lsm_license_src"):
        "Confirm safe path first (Recommended)",
    ("srx-license-signature-maintenance", "lsm_cluster"):
        "Detect topology first (Recommended)",
    ("srx-license-signature-maintenance", "lsm_transport"):
        "Probe transport first (Recommended)",
    ("srx-license-signature-maintenance", "lsm_rollout"):
        "Pilot then bounded batches (Recommended)",
    ("srx-dynamic-ip-feed", "dif_release"):
        "Discover first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_source"):
        "Inspect source first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_tls"):
        "Verify chain first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_auth"):
        "Verify endpoint first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_route"):
        "Trace route first (Recommended)",
    ("srx-initial-setup", "sis_entry_state"):
        "Assess the device first (Recommended)",
    ("srx-initial-setup", "sis_change_authority"):
        "Read-only assessment (Recommended)",
    ("srx-initial-setup", "sis_console"):
        "Confirm console access first (Recommended)",
    ("srx-initial-setup", "sis_platform"):
        "Read platform from device (Recommended)",
    ("srx-initial-setup", "sis_task"):
        "Assess and report gaps (Recommended)",
    ("srx-initial-setup", "sis_policy_model"):
        "Confirm policy model first (Recommended)",
    ("srx-ipsec-hub-spoke", "hsvpn_release"):
        "Discover first (Recommended)",
    ("srx-ipsec-hub-spoke", "hsvpn_topo"):
        "Map topology first (Recommended)",
    ("srx-ipsec-hub-spoke", "hsvpn_route"):
        "Inspect routes first (Recommended)",
    ("srx-ipsec-hub-spoke", "hsvpn_evidence"):
        "Inventory evidence (Recommended)",
    ("srx-mnha", "mnha_release"):
        "Discover first (Recommended)",
    ("srx-mnha", "mnha_migrate"):
        "Inspect starting state (Recommended)",
    ("srx-mnha", "mnha_topo"):
        "Map topology first (Recommended)",
    ("srx-mpls-in-flow", "mpls_release"):
        "Discover first (Recommended)",
    ("srx-mpls-in-flow", "mpls_role"):
        "Confirm role first (Recommended)",
    ("srx-mpls-in-flow", "mpls_signal"):
        "Inspect signaling first (Recommended)",
    ("srx-mpls-in-flow", "mpls_vrf"):
        "Inventory VRFs first (Recommended)",
    ("srx-nat", "nat_release"):
        "Discover first (Recommended)",
    ("srx-nat", "nat_tuple"):
        "Trace tuple first (Recommended)",
    ("srx-nat", "nat_context"):
        "Inspect full context first (Recommended)",
    ("srx-nat", "nat_reach"):
        "Trace reachability first (Recommended)",
    ("srx-nat", "nat_return"):
        "Unknown—trace first (Recommended)",
    ("srx-nat", "nat_evidence"):
        "Inventory evidence (Recommended)",
    ("srx-policy", "policy_release"):
        "Discover first (Recommended)",
    ("srx-policy", "policy_flow"):
        "Map flow first (Recommended)",
    ("srx-policy", "policy_nat"):
        "Trace first (Recommended)",
    ("ngfw-compliance", "cmmc_stage"):
        "Confirm stage first (Recommended)",
    ("firewall-best-practices-audit", "audit_depth"):
        "Confirm detail first (Recommended)",
    ("firewall-config-diff", "diff_output"):
        "Confirm detail first (Recommended)",
    ("firewall-config-diff", "diff_format"):
        "Confirm format first (Recommended)",
    ("deploy-sd-onprem-proxmox", "sd_size"):
        "Measure requirements first (Recommended)",
    ("srx-advpn", "advpn_route"):
        "Confirm model first (Recommended)",
    ("srx-autovpn-full-tunnel", "autovpn_traffic"):
        "Confirm model first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_session"):
        "Confirm behavior first (Recommended)",
    ("srx-dynamic-ip-feed", "dif_poll"):
        "Confirm cadence first (Recommended)",
    ("srx-ipsec-hub-spoke", "hsvpn_traffic"):
        "Confirm model first (Recommended)",
    ("srx-mnha", "mnha_route"):
        "Design from topology first (Recommended)",
    ("srx-mpls-in-flow", "mpls_policy"):
        "Confirm architecture first (Recommended)",
    ("srx-policy", "policy_model"):
        "Confirm architecture first (Recommended)",
    ("firewall-config-conversion", "convert_source"):
        "Confirm platform first (Recommended)",
    ("parsing-cisco-configs", "cisco_platform"):
        "Confirm platform first (Recommended)",
    ("parsing-palo-configs", "palo_format"):
        "Confirm format first (Recommended)",
    ("parsing-palo-configs", "palo_scope"):
        "Confirm context first (Recommended)",
    ("parsing-palo-configs", "palo_inheritance"):
        "Confirm inheritance first (Recommended)",
    ("parsing-srx-configs", "srxp_format"):
        "Confirm format first (Recommended)",
    ("srx-advpn", "advpn_gateway"):
        "Verify support first (Recommended)",
    ("srx-mnha", "mnha_objective"):
        "Confirm objective first (Recommended)",
    ("ngfw-compliance", "soc2_tsc"):
        "Confirm categories first (Recommended)",
    ("firewall-best-practices-audit", "audit_scope"):
        "Inventory components first (Recommended)",
    ("firewall-best-practices-audit", "audit_boundary"):
        "Map boundary first (Recommended)",
}

# These final-review findings require exact, single-axis option sets, not only a
# safe first label.
EXACT_OPTION_LABELS = {
    ("deploy-srx-chassis-cluster-proxmox", "cc_change_authority"): (
        "Read-only assessment (Recommended)",
        "Propose then confirm",
        "Approved to apply",
    ),
    ("deploy-srx-chassis-cluster-proxmox", "cc_task"): (
        "Assess before building (Recommended)",
        "Troubleshoot an existing cluster",
        "Audit readiness",
    ),
    ("deploy-srx-chassis-cluster-proxmox", "cc_fabric_segment"): (
        "Inspect the host first (Recommended)",
        "Use a supplied jumbo bridge",
        "Create a dedicated bridge",
    ),
    ("deploy-srx-chassis-cluster-proxmox", "cc_nic_layout"): (
        "Inspect the guests first (Recommended)",
        "Purpose-built for clustering",
        "Standalone-shaped",
    ),
    ("deploy-srx-chassis-cluster-proxmox", "cc_cluster_id"): (
        "Enumerate existing clusters first (Recommended)",
        "Use the supplied identifier",
    ),
    ("ngfw-compliance", "cis_version"): (
        "Confirm version first (Recommended)",
        "Use supplied CIS v8.1",
        "Use supplied CIS v8",
    ),
    ("ngfw-compliance", "cis_scope"): (
        "Inventory estate first (Recommended)",
        "Use supplied full estate",
        "Use supplied named boundary",
    ),
    ("ngfw-compliance", "cmmc_basis"): (
        "Confirm framework first (Recommended)",
        "Use supplied CMMC Level 2",
        "Use supplied NIST revision",
    ),
    ("ngfw-compliance", "cmmc_overlay"): (
        "Inventory overlays first (Recommended)",
        "Use supplied overlay",
        "Standard only",
    ),
    ("ngfw-compliance", "cmmc_assets"): (
        "Inventory assets first (Recommended)",
        "Use supplied CUI boundary",
        "Use supplied enterprise scope",
    ),
    ("firewall-best-practices-audit", "audit_evidence"): (
        "Inventory evidence (Recommended)",
        "Use supplied artifacts",
        "Approved live collection",
    ),
    ("firewall-config-diff", "diff_ignore"): (
        "Stop pending allowlist (Recommended)",
        "Use supplied complete allowlist",
        "Use no exclusions",
    ),
    ("ngfw-compliance", "hipaa_vendor"): (
        "Inventory paths first (Recommended)",
        "Use supplied all paths",
        "Use supplied named paths",
    ),
    ("parsing-cisco-configs", "cisco_goal"): (
        "Confirm depth first (Recommended)",
        "Use full normalization",
        "Use focused extraction",
    ),
    ("parsing-fortinet-configs", "forti_goal"): (
        "Confirm depth first (Recommended)",
        "Use full normalization",
        "Use focused extraction",
    ),
    ("parsing-palo-configs", "palo_goal"): (
        "Confirm depth first (Recommended)",
        "Use full normalization",
        "Use focused extraction",
    ),
    ("parsing-srx-configs", "srxp_goal"): (
        "Confirm depth first (Recommended)",
        "Use full normalization",
        "Use focused extraction",
    ),
    ("ngfw-compliance", "ngfw_framework"): (
        "Confirm framework first (Recommended)",
        "Use supplied single framework",
        "Use supplied multiple frameworks",
    ),
    ("ngfw-compliance", "pci_version"): (
        "Confirm version first (Recommended)",
        "Use supplied PCI DSS 4.0.1",
        "Use supplied other version",
    ),
    ("ngfw-compliance", "pci_overlay"): (
        "Inventory overlays first (Recommended)",
        "Use supplied overlay",
        "Standard only",
    ),
    ("deploy-sd-onprem-proxmox", "sd_stage"): (
        "Inspect stage first (Recommended)",
        "Plan supplied fresh deployment",
        "Troubleshoot supplied deployment",
    ),
    ("deploy-sd-onprem-proxmox", "sd_proxmox"): (
        "Inspect state first (Recommended)",
        "Plan supplied new VM",
        "Assess supplied existing VM",
    ),
    ("deploy-sd-onprem-proxmox", "sd_transfer"): (
        "Confirm method first (Recommended)",
        "Use supplied HTTPS",
        "Use supplied SCP",
    ),
    ("srx-advpn", "advpn_evidence"): (
        "Inventory evidence (Recommended)",
        "Use supplied artifacts",
        "Approved live collection",
    ),
    ("srx-autovpn-full-tunnel", "autovpn_evidence"): (
        "Inventory evidence (Recommended)",
        "Use supplied artifacts",
        "Approved live collection",
    ),
    ("srx-disa-stig-compliance", "stig_source"): (
        "Confirm release first (Recommended)",
        "Use supplied Y25M01",
        "Use supplied other release",
    ),
    ("srx-disa-stig-compliance", "stig_scope"): (
        "Map scope first (Recommended)",
        "Use supplied device scope",
        "Use supplied named context",
    ),
    ("srx-license-signature-maintenance", "lsm_license_src"): (
        "Confirm safe path first (Recommended)",
        "Use supplied external path",
        "No license file",
    ),
    ("srx-license-signature-maintenance", "lsm_transport"): (
        "Probe transport first (Recommended)",
        "Use supplied default mode",
        "Use supplied legacy mode",
    ),
    ("srx-dynamic-ip-feed", "dif_source"): (
        "Inspect source first (Recommended)",
        "Use supplied endpoint",
        "Design new endpoint",
    ),
    ("srx-dynamic-ip-feed", "dif_tls"): (
        "Verify chain first (Recommended)",
        "Use supplied public CA",
        "Use supplied private CA",
    ),
    ("srx-dynamic-ip-feed", "dif_auth"): (
        "Verify endpoint first (Recommended)",
        "Use supplied single auth",
        "Use supplied combined auth",
    ),
    ("srx-ipsec-hub-spoke", "hsvpn_evidence"): (
        "Inventory evidence (Recommended)",
        "Use supplied artifacts",
        "Approved live collection",
    ),
    ("srx-mnha", "mnha_service"): (
        "Inventory services first (Recommended)",
        "Use supplied core-only bundle",
        "Use supplied core-plus-IPsec",
    ),
    ("srx-mpls-in-flow", "mpls_service"): (
        "Confirm services first (Recommended)",
        "Use supplied base-only bundle",
        "Use supplied enhanced bundle",
    ),
    ("srx-nat", "nat_family"): (
        "Identify family first (Recommended)",
        "NAT44",
        "NAT64",
    ),
    ("srx-nat", "nat_evidence"): (
        "Inventory evidence (Recommended)",
        "Use supplied artifacts",
        "Approved live collection",
    ),
    ("srx-nat", "nat_context"): (
        "Inspect full context first (Recommended)",
        "Use supplied complete context",
        "Stop pending context",
    ),
    ("srx-policy", "policy_service"): (
        "Confirm services first (Recommended)",
        "Use supplied base-only bundle",
        "Use supplied enhanced bundle",
    ),
    ("srx-policy", "policy_ip"): (
        "Dual-stack (Recommended)",
        "IPv4 only",
        "IPv6 only",
    ),
    ("srx-policy", "policy_session"): (
        "Leave existing sessions (Recommended)",
        "Clear targeted sessions",
        "Maintenance-window reset",
    ),
    ("ngfw-compliance", "hipaa_role"): (
        "Confirm responsibility (Recommended)",
        "Use supplied single-role scope",
        "Use supplied combined scope",
    ),
    ("ngfw-compliance", "soc2_vendor"): (
        "Inventory vendors first (Recommended)",
        "Use supplied uniform treatment",
        "Use supplied mixed treatment",
    ),
    ("ngfw-compliance", "cmmc_stage"): (
        "Confirm stage first (Recommended)",
        "Use supplied pre-assessment",
        "Use supplied formal assessment",
    ),
    ("firewall-best-practices-audit", "audit_depth"): (
        "Confirm detail first (Recommended)",
        "Use supplied full detail",
        "Use supplied material-only detail",
    ),
    ("firewall-config-diff", "diff_output"): (
        "Confirm detail first (Recommended)",
        "Use supplied full report",
        "Use supplied material summary",
    ),
    ("firewall-config-diff", "diff_format"): (
        "Confirm format first (Recommended)",
        "Use supplied human-readable",
        "Use supplied machine-readable",
    ),
    ("deploy-sd-onprem-proxmox", "sd_size"): (
        "Measure requirements first (Recommended)",
        "Use supplied final flavor",
    ),
    ("srx-advpn", "advpn_route"): (
        "Confirm model first (Recommended)",
        "Use supplied OSPF P2MP",
        "Use supplied other model",
    ),
    ("srx-autovpn-full-tunnel", "autovpn_traffic"): (
        "Confirm model first (Recommended)",
        "Use supplied full backhaul",
        "Use supplied split tunnel",
    ),
    ("srx-autovpn-full-tunnel", "autovpn_auth"): (
        "Confirm auth first (Recommended)",
        "Use supplied PKI model",
        "Use supplied unique-PSK model",
    ),
    ("srx-dynamic-ip-feed", "dif_session"): (
        "Confirm behavior first (Recommended)",
        "Use supplied new-sessions-only",
        "Use supplied targeted clear",
    ),
    ("srx-dynamic-ip-feed", "dif_poll"): (
        "Confirm cadence first (Recommended)",
        "Use supplied standard interval",
        "Use supplied custom interval",
    ),
    ("srx-ipsec-hub-spoke", "hsvpn_traffic"): (
        "Confirm model first (Recommended)",
        "Use supplied central backhaul",
        "Use supplied split tunnel",
    ),
    ("srx-mnha", "mnha_route"): (
        "Design from topology first (Recommended)",
        "Use supplied complete design",
    ),
    ("srx-mpls-in-flow", "mpls_policy"): (
        "Confirm architecture first (Recommended)",
        "Use supplied policy groups",
        "Use supplied VRF-to-zone",
    ),
    ("srx-policy", "policy_model"): (
        "Confirm architecture first (Recommended)",
        "Use supplied global policy",
        "Use supplied zone-pair policy",
    ),
    ("parsing-cisco-configs", "cisco_platform"): (
        "Confirm platform first (Recommended)",
        "Use supplied Cisco ASA",
        "Use supplied Cisco FTD",
    ),
    ("parsing-palo-configs", "palo_format"): (
        "Confirm format first (Recommended)",
        "Use supplied PAN-OS XML",
        "Use supplied set format",
    ),
    ("parsing-palo-configs", "palo_scope"): (
        "Confirm context first (Recommended)",
        "Use supplied all-context scope",
        "Use supplied named-context scope",
    ),
    ("parsing-palo-configs", "palo_inheritance"): (
        "Confirm inheritance first (Recommended)",
        "Use supplied effective resolution",
        "Use supplied local-only treatment",
    ),
    ("parsing-srx-configs", "srxp_format"): (
        "Confirm format first (Recommended)",
        "Use supplied display set",
        "Use supplied hierarchical",
    ),
    ("srx-advpn", "advpn_gateway"): (
        "Verify support first (Recommended)",
        "Use supplied supported static",
        "Use supplied supported dynamic",
    ),
    ("srx-mnha", "mnha_objective"): (
        "Confirm objective first (Recommended)",
        "Use supplied continuity priority",
        "Use supplied convergence priority",
    ),
    ("ngfw-compliance", "soc2_tsc"): (
        "Confirm categories first (Recommended)",
        "Use supplied security-only scope",
        "Use supplied expanded scope",
    ),
    ("firewall-best-practices-audit", "audit_scope"): (
        "Inventory components first (Recommended)",
        "Use supplied full-component scope",
        "Use supplied limited-component scope",
    ),
    ("firewall-best-practices-audit", "audit_boundary"): (
        "Map boundary first (Recommended)",
        "Use supplied all-context boundary",
        "Use supplied named-context boundary",
    ),
    ("firewall-config-conversion", "convert_source"): (
        "Confirm platform first (Recommended)",
        "Use supplied exact platform",
        "Analyze as unknown source",
    ),
}


class DuplicateJSONKeyError(ValueError):
    """Raised when a package catalog repeats a JSON member name."""

    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


def object_with_unique_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKeyError(key)
        result[key] = value
    return result


def sentence(value: str) -> str:
    """Convert the plan's sentence fragment notation to serialized text."""
    value = value.strip()
    return value[:1].upper() + value[1:] + "."


def normalize_markdown_row(raw_row: str) -> str:
    """Join Markdown-wrapped lines without collapsing same-line whitespace."""
    return " ".join(line.strip() for line in raw_row.splitlines())


def reject_noncanonical_whitespace(
    skill: str,
    question_id: str,
    field_name: str,
    value: str,
) -> None:
    if "\t" in value or "  " in value:
        raise ValueError(
            f"{PLAN_PATH}: {skill}/{question_id} noncanonical whitespace "
            f"in {field_name}"
        )


def parse_plan_row(skill: str, question_id: str, raw_row: str) -> dict[str, object]:
    flat_row = normalize_markdown_row(raw_row)
    match = PLAN_ROW_CONTENT_RE.fullmatch(flat_row)
    if not match:
        raise ValueError(
            f"{PLAN_PATH}: cannot parse Appendix A row {skill}/{question_id}"
        )

    option_matches = list(PLAN_OPTION_RE.finditer(match.group("options")))
    if len(option_matches) not in (2, 3):
        raise ValueError(
            f"{PLAN_PATH}: {skill}/{question_id} has "
            f"{len(option_matches)} parseable options"
        )

    ask_when = match.group("ask_when")
    for field_name in ("ask_when", "header", "question"):
        reject_noncanonical_whitespace(
            skill,
            question_id,
            field_name,
            match.group(field_name),
        )
    for option in option_matches:
        reject_noncanonical_whitespace(
            skill,
            question_id,
            "label",
            option.group("label"),
        )
        reject_noncanonical_whitespace(
            skill,
            question_id,
            "description",
            option.group("description"),
        )
    if (skill, question_id) in PLAN_ASK_WHEN_THE_IDS:
        ask_when = f"the {ask_when}"

    return {
        "id": question_id,
        "ask_when": sentence(ask_when),
        "header": match.group("header"),
        "question": match.group("question"),
        "options": [
            {
                "label": option.group("label"),
                "description": sentence(option.group("description")),
            }
            for option in option_matches
        ],
    }


def parse_plan_catalogs() -> dict[str, list[dict[str, object]]]:
    text = PLAN_PATH.read_text(encoding="utf-8")
    analysis = STRUCTURAL_VALIDATOR.analyze_markdown(text)
    active_markdown = analysis.active_text
    if analysis.raw_html_lines:
        raise ValueError(f"{PLAN_PATH}: raw HTML block syntax is not allowed")
    equivalent_markers = [
        heading
        for heading in analysis.headings
        if heading.level == 2
        and heading.content == "Appendix A: Exact question catalogs"
    ]
    noncanonical_markers = [
        heading
        for heading in equivalent_markers
        if heading.style == "atx"
        and not any(
            line.source_start == heading.source_start
            and line.content.rstrip(" \t") == APPENDIX_MARKER
            for line in analysis.lines
        )
    ]
    if noncanonical_markers:
        raise ValueError(f"{PLAN_PATH}: noncanonical Appendix A marker")
    if len(equivalent_markers) != 1:
        raise ValueError(
            f"{PLAN_PATH}: expected exactly one active Appendix A marker"
        )
    marker_matches = list(
        re.finditer(
            rf"^{re.escape(APPENDIX_MARKER)}[ \t]*\r?$",
            active_markdown,
            re.MULTILINE,
        )
    )
    if len(marker_matches) != 1:
        raise ValueError(f"{PLAN_PATH}: missing {APPENDIX_MARKER!r}")
    appendix_start = marker_matches[0].start()
    active_appendix = analysis.normalized_from(appendix_start)
    normalized_appendix = active_appendix
    lookalikes = list(PLAN_SECTION_LOOKALIKE_RE.finditer(normalized_appendix))
    catalogs: dict[str, list[dict[str, object]]] = {}

    seen_skills: set[str] = set()
    for lookalike in lookalikes:
        identity = PLAN_SECTION_IDENTITY_RE.match(lookalike.group("heading"))
        if identity is None:
            continue
        skill = identity.group("skill")
        if skill in seen_skills:
            raise ValueError(
                f"{PLAN_PATH}: duplicate Appendix A skill section {skill!r}"
            )
        seen_skills.add(skill)
    for lookalike in lookalikes:
        if PLAN_SECTION_RE.fullmatch(lookalike.group("heading")) is None:
            raise ValueError(
                f"{PLAN_PATH}: noncanonical Appendix A heading "
                f"{lookalike.group('heading').rstrip()!r}"
            )
    sections = list(PLAN_SECTION_RE.finditer(active_appendix))
    if len(sections) != len(EXPECTED_SKILLS):
        raise ValueError(
            f"{PLAN_PATH}: expected exactly {len(EXPECTED_SKILLS)} Appendix A "
            f"sections, found {len(sections)}"
        )

    for index, section in enumerate(sections):
        skill = section.group("skill")
        section_number = section.group("number")
        expected_number = index + 1
        expected_skill = EXPECTED_SKILLS[index]
        if section_number != str(expected_number) or skill != expected_skill:
            raise ValueError(
                f"{PLAN_PATH}: expected Appendix A.{expected_number} "
                f"`{expected_skill}`, found Appendix A.{section_number} "
                f"`{skill}`"
            )
        body_end = (
            sections[index + 1].start()
            if index + 1 < len(sections)
            else len(active_appendix)
        )
        body = active_appendix[section.end() : body_end]
        rows = list(PLAN_ROW_RE.finditer(body))
        catalogs[skill] = []
        for row_index, row in enumerate(rows):
            row_end = (
                rows[row_index + 1].start()
                if row_index + 1 < len(rows)
                else len(body)
            )
            raw_row = body[row.end() : row_end].strip()
            catalogs[skill].append(
                parse_plan_row(skill, row.group("id"), raw_row)
            )

    return catalogs


def parse_catalog_file(path: Path) -> list[dict[str, object]]:
    """Validate one catalog file structurally and return its questions."""
    text = path.read_text(encoding="utf-8")
    structural_errors = STRUCTURAL_VALIDATOR.validate_catalog(path, text)
    if structural_errors:
        raise ValueError("; ".join(structural_errors))
    matches = STRUCTURAL_VALIDATOR.active_top_level_catalog_matches(text)
    try:
        payload = json.loads(
            matches[0].group("payload"),
            object_pairs_hook=object_with_unique_keys,
        )
    except DuplicateJSONKeyError as exc:
        raise ValueError(
            f"{path}: duplicate JSON object key {exc.key!r}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON catalog: {exc}") from exc
    questions = payload.get("questions") if isinstance(payload, dict) else None
    if not isinstance(questions, list):
        raise ValueError(f"{path}: questions must be a list")
    return questions


def parse_reference_catalogs() -> dict[str, list[dict[str, object]]]:
    """A skill's catalog is its top-level file, then every nested file by path.

    Nested catalogs (one per framework directory) get exactly the checks a
    top-level catalog gets, and the skill-level rules (a catalog in every
    framework directory, no id twice) are enforced as well.
    """
    catalogs: dict[str, list[dict[str, object]]] = {}
    for skill in EXPECTED_SKILLS:
        skill_dir = SKILLS_DIR / skill
        questions = parse_catalog_file(
            skill_dir / "references" / "runtime-intake.md"
        )
        for nested in STRUCTURAL_VALIDATOR.nested_catalog_paths(skill_dir):
            questions = questions + parse_catalog_file(nested)
        skill_errors = STRUCTURAL_VALIDATOR.validate_nested_catalogs(skill_dir)
        if skill_errors:
            raise ValueError("; ".join(skill_errors))
        catalogs[skill] = questions
    return catalogs


def build_question_index(
    catalogs: dict[str, list[dict[str, object]]],
) -> dict[tuple[str, str], list[dict[str, object]]]:
    index: dict[tuple[str, str], list[dict[str, object]]] = {}
    for skill, questions in catalogs.items():
        for question in questions:
            question_id = question.get("id")
            if isinstance(question_id, str):
                index.setdefault((skill, question_id), []).append(question)
    return index


def catalog_sha256(questions: list[dict[str, object]]) -> str:
    canonical = json.dumps(
        questions,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def plural(count: int, singular: str, plural_form: str | None = None) -> str:
    if count == 1:
        return singular
    return plural_form or f"{singular}s"


def equality_error(
    skill: str,
    plan_questions: list[dict[str, object]],
    reference_questions: list[dict[str, object]],
) -> str:
    plan_json = json.dumps(plan_questions, indent=2, ensure_ascii=False).splitlines()
    reference_json = json.dumps(
        reference_questions, indent=2, ensure_ascii=False
    ).splitlines()
    diff = "\n".join(
        difflib.unified_diff(
            plan_json,
            reference_json,
            fromfile=f"plan:{skill}",
            tofile=f"reference:{skill}",
            lineterm="",
        )
    )
    return f"{skill}: Appendix A/reference catalog mismatch\n{diff}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", nargs="?", choices=EXPECTED_SKILLS)
    args = parser.parse_args()

    try:
        plan_catalogs = parse_plan_catalogs()
        reference_catalogs = parse_reference_catalogs()
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    errors: list[str] = []
    plan_index = build_question_index(plan_catalogs)
    reference_index = build_question_index(reference_catalogs)
    manifest_keys = set(SAFE_FIRST_LABELS) | set(EXACT_OPTION_LABELS)

    for key in sorted(manifest_keys):
        for source, index in (
            ("Appendix A", plan_index),
            ("package references", reference_index),
        ):
            resolved = len(index.get(key, []))
            if resolved != 1:
                errors.append(
                    f"{key[0]}/{key[1]}: safety manifest key resolves "
                    f"{resolved} times in {source}, expected exactly once"
                )

    selected_skills = (args.skill,) if args.skill else EXPECTED_SKILLS
    for skill in selected_skills:
        plan_questions = plan_catalogs[skill]
        reference_questions = reference_catalogs[skill]
        if plan_questions != reference_questions:
            errors.append(equality_error(skill, plan_questions, reference_questions))
        actual_digest = catalog_sha256(reference_questions)
        expected_digest = EXPECTED_CATALOG_SHA256[skill]
        if actual_digest != expected_digest:
            errors.append(
                f"{skill}: canonical catalog digest mismatch "
                f"{actual_digest!r}; expected {expected_digest!r}"
            )

    for (skill, question_id), expected_label in SAFE_FIRST_LABELS.items():
        if skill not in selected_skills:
            continue
        matches = reference_index.get((skill, question_id), [])
        if len(matches) != 1:
            continue
        options = matches[0].get("options")
        actual_label = (
            options[0].get("label")
            if isinstance(options, list)
            and options
            and isinstance(options[0], dict)
            else None
        )
        if actual_label != expected_label:
            errors.append(
                f"{skill}/{question_id}: unsafe recommended label "
                f"{actual_label!r}; expected {expected_label!r}"
            )

    for (skill, question_id), expected_labels in EXACT_OPTION_LABELS.items():
        if skill not in selected_skills:
            continue
        matches = reference_index.get((skill, question_id), [])
        if len(matches) != 1:
            continue
        options = matches[0].get("options")
        actual_labels = (
            tuple(
                option.get("label") if isinstance(option, dict) else None
                for option in options
            )
            if isinstance(options, list)
            else ()
        )
        if actual_labels != expected_labels:
            errors.append(
                f"{skill}/{question_id}: overlapping or mixed-axis labels "
                f"{actual_labels!r}; expected {expected_labels!r}"
            )

    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1

    selected_count = len(selected_skills)
    safe_count = sum(
        skill in selected_skills for skill, _question_id in SAFE_FIRST_LABELS
    )
    tuple_count = sum(
        skill in selected_skills for skill, _question_id in EXACT_OPTION_LABELS
    )
    print(
        f"OK: {selected_count} selected plan/reference "
        f"{plural(selected_count, 'catalog')}; parsed all "
        f"{len(EXPECTED_SKILLS)} catalogs and resolved all manifest keys; "
        f"{safe_count} {plural(safe_count, 'safe default')}; "
        f"{tuple_count} exact {plural(tuple_count, 'option tuple')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
