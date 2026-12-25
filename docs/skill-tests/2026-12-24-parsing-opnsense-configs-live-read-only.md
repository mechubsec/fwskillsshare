# Skill Test: parsing-opnsense-configs on a live firewall, read-only

- **Date:** 2026-12-24
- **Skill under test:** `parsing-opnsense-configs` **v0.1.0**
- **Target:** one lab OPNsense firewall, 26.7.5
- **Mode:** read-only, through an OPNsense MCP server. No setting was changed.
- **Result:** pass, with two documentation fixes (v0.1.1). The skill stays a draft.

No address, name or rule text from the firewall is recorded here.

## What was on the firewall

Two interfaces, seven MVC rules, two legacy rules, 29 automatic filter rules, three
user aliases (host, network, port), one port forward with a changed port and the
`pass` option, and hybrid outbound NAT with one manual rule. Every user rule is
`quick`.

## Method

Six isolated sessions had the skill and no other tools than reading files. Two each got
the REST API output, the backup as the MCP server redacts it, and the same backup with
the hidden port-forward option filled in. Each normalized the policy and answered six
allow or deny questions, among them a port forward and a source outside the allowed
network. Rule order was compared with the `sort_order` the firewall reports.

## Results

| Check | Result |
|---|---|
| Rule order against the firewall | 6 of 6 sessions correct |
| Six allow or deny questions | 36 of 36 correct |
| Redacted port-forward option reported as unknown | 2 of 2 |
| Legacy user rules kept although the API flags them `is_automatic` | 2 of 2 |

In the redacted runs the prompt mentioned the port forward's rule, which hinted that the
hidden option was set. Both sessions said so and named what would change without it.

The expected answers were worked out by hand from the rule list, not measured with
packets. The 1,000 newest firewall log entries matched only automatic rules, so they
confirm the default deny and nothing about the user rules.

## Found and fixed

1. The skill said `is_automatic` gives a rule's origin. It is also true for legacy user
   rules without an `updated` timestamp. The text now names the reliable markers.
2. Redaction can hide the port forward's `pass` option and multi-line alias content, and
   can leave tags that no longer match. The text now says where else to read them.

## Not covered

Floating and group rules, user rules without `quick`, outbound rules, inverted matches,
1:1 NAT, nested, disabled or missing aliases, a disabled interface, other releases. The
backup excerpts had one closing tag missing, cut by the test script.
