# Worked Example

Input: `fixture-minimal-input.md`. Full output: `fixture-expected-output.json`.

## Detect and check switches

Root is `<opnsense>`. pf is enabled, anti-lockout is on, outbound NAT mode is
`automatic`, no `<bridges>`.

## Zones and objects

Zones `wan` and `lan` take the assigned keys; `descr` becomes the description.
`<network>lan</network>` and `<source_net>lan</source_net>` are the macro for
the LAN network, object `__lan_network`. `wanip` is object `wanip`. The port
alias `web_ports` is used with tcp, so it becomes service group `web_ports-tcp`.

## Collect and order

| Source rule | Origin | Priority | Quick | Position |
|---|---|---|---|---|
| Block outbound SMTP | MVC | 400000 | no | seq 100 |
| Reject partner range | MVC | 400000 | yes | seq 200 |
| Allow LAN out | legacy | 400000 | yes (no `quick`, not floating) | 1 |
| Old direct web access | legacy | 400000 | yes | 2, disabled |
| Publish web server (`pass: rule`) | NAT | 500000 | yes | |

Automatic: default deny (1, non-quick), bogon and private blocks on `wan` and
anti-lockout on `lan` (5, quick).

First-match order: anti-lockout, bogons, private, Reject partner range, Allow
LAN out, Old direct web access, Publish web server, then the non-quick rules
reversed: Block outbound SMTP, default deny.

## The trap

Read top to bottom, the configuration says LAN cannot send SMTP. It can: the
SMTP block is not quick, and the later quick `Allow LAN out` matches first. In
the output the block sits after the allow, where a shadow check finds it. State
this to the user as a finding.

## NAT

The port forward matches tcp 8443 on the WAN address and translates to
`web_server:443`. The match port has no field, so it goes in `description` with
a warning, and the filter policy uses the **translated** address and port.
Automatic mode on the only gateway interface gives one derived source NAT rule.

## Secrets and residual

`system/user/password` is present; only that fact is recorded. Automatic rules
that are not policies are listed in `residual_raw`.
