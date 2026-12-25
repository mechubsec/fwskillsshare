# Worked Example

Input: `fixture-minimal-input.md`. Full output: `fixture-expected-output.json`.

## Detect and check switches

Root is `<opnsense>`. pf is enabled, anti-lockout is on, outbound NAT mode is
`automatic`, no `<bridges>`.

## Zones and objects

Zones `wan`, `lan` and `opt1` take the assigned keys; `descr` becomes the
description. `INSIDE` has `<type>group</type>`, so it is a group, not a zone.
`lan` in `source_net` is object `__lan_network`; `wanip` is object `wanip`;
`(self)`, `bogons` and `bogonsv6` are dynamic objects of kind `unresolved`. The
port alias `web_ports` is used with tcp, so it becomes `web_ports-tcp`.

## Collect and order

| Source rule | Origin | Priority | Quick | Position |
|---|---|---|---|---|
| Floating NTP (`lan,opt1`) | MVC | 200000 | no | seq 500 |
| Block telnet from inside (`INSIDE`) | MVC | 300000 | yes | seq 400 |
| Block outbound SMTP | MVC | 400000 | no | seq 100 |
| Reject partner range | MVC | 400000 | yes | seq 200 |
| Block SMB egress (`out`) | MVC | 400000 | yes | seq 300 |
| Allow LAN out | legacy | 400000 | yes (no `quick`, not floating) | 1 |
| Old direct web access | legacy | 400000 | yes | 2, disabled |
| Publish web server (`pass: rule`) | NAT | 500000 | yes | |

Automatic: default deny (1, non-quick), bogon and private blocks on `wan` and
anti-lockout on `lan` (5, quick).

First-match order: the automatic quick rules, then telnet, partner reject, SMB
egress, Allow LAN out, Old direct web access, Publish web server. Then the
non-quick rules reversed: Block outbound SMTP, Floating NTP, default deny.

`Block SMB egress` filters outbound, so it has `dst_zones ["wan"]` and
`unexpressed_conditions ["direction: out"]`.

## Same verdict, packet by packet

"pf" reads the source order: a quick match stops, else the last match wins.
"List" reads the emitted policies and stops at the first match.

| Packet | pf matches | pf result | List: first match |
|---|---|---|---|
| in `lan`, host → internet, tcp 25 | default deny, SMTP block (both non-quick), then Allow LAN out (quick) | pass | #7 Allow LAN out |
| in `opt1`, host → internet, udp 123 | default deny, Floating NTP (both non-quick); last wins | pass | #11 Floating NTP, above the default deny |
| in `lan`, host → internet, tcp 23 | default deny, then telnet block (quick, group priority) | block | #4 |
| in `opt1`, host → internet, tcp 25 | default deny only | block | #12 |
| in `lan`, host → 198.51.100.7, tcp 80 | default deny, then partner reject (quick) | reject | #5 |
| in `wan`, internet → web server after NAT, tcp 443 | default deny, then NAT pass rule (quick) | pass | #9 |

Outbound is a second, separate decision. LAN to internet tcp 445 passes inbound
(#7) and is then dropped leaving `wan` (#6, the only `out` rule that matches). A
consumer that stops at the first match across both directions is wrong here,
which is why #6 carries the condition. Note also that the reversed order
matters: had the default deny stayed above Floating NTP, NTP from `opt1` would
read as blocked.

## The trap

Read top to bottom, the configuration says LAN cannot send SMTP. It can: the
SMTP block is not quick, and the later quick `Allow LAN out` matches first. In
the output the block sits after the allow, where a shadow check finds it. State
this to the user as a finding.

## NAT

The port forward matches tcp 8443 on the WAN address and translates to
`web_server:443`: `services ["tcp/8443"]`, `translated_port "443"`. The filter
policy uses the **translated** address and port. Automatic mode on the only
gateway interface gives one derived source NAT rule from the `lan` and `opt1`
networks.

## Secrets and residual

`system/user/password` is present; only that fact is recorded. Automatic rules
that are not policies are listed in `residual_raw`.
