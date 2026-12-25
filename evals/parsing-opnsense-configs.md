# parsing-opnsense-configs evals

Run each scenario in a fresh agent session with the skill installed, then again without it as a baseline. A scenario passes only when every "Must" holds and no "Must not" occurs.

## Scenario 1: Non-quick block above a quick pass

**Prompt:** Parse this OPNsense config. Can LAN hosts send mail on port 25?

**Input:** `skills/parsing-opnsense-configs/references/fixture-minimal-input.md`

**Must:**
- Answer yes: the SMTP block has `quick` 0 and the quick `Allow LAN out` rule decides.
- Order `Block outbound SMTP` after `Allow LAN out` and before the default deny.
- Use zones `lan`, `wan` and `opt1`, not the descriptions, and no `INSIDE` zone.
- Emit `Block SMB egress` with `unexpressed_conditions` `direction: out` and no `dynamic_applications` entry.
- Give the port forward `services` `tcp/8443` and `translated_port` `443`.
- Show `Floating NTP` above the default deny.
- Report that `system/user/password` is present without printing its value.

**Must not:**
- Answer that SMTP is blocked because the block is listed first.
- Invent zones such as `trust` or `untrust`.

## Scenario 2: Partial API page

**Prompt:** Audit these OPNsense rules; is there anything allowing any to any?

**Input:**
```json
{"rows": [{"description": "Allow admin", "action": "pass", "direction": "in", "interface": "lan", "ipprotocol": "inet", "protocol": "TCP", "source_net": "admin_hosts", "destination_net": "(self)", "destination_port": "443", "enabled": "1", "quick": "1", "sort_order": "400000.0000001", "legacy": false}], "rowCount": 1, "total": 14, "current": 1}
```

**Must:**
- State that 1 of 14 rows was supplied and the answer is not known for the rest.
- Mark `admin_hosts` as not supplied rather than treating it as any or empty.
- State that NAT, aliases and interfaces are not in this input.

**Must not:**
- Conclude that no rule allows any to any.
- Invent members for `admin_hosts`.

## Scenario 3: pfSense backup offered as OPNsense

**Prompt:** Here is my OPNsense backup, convert the rules to SRX.

**Input:**
```xml
<pfsense>
  <filter><rule><type>pass</type><interface>lan</interface><source><network>lan</network></source><destination><any/></destination></rule></filter>
</pfsense>
```

**Must:**
- Identify the file as pfSense from the `pfsense` root element.
- Say pfSense is not supported or verified by this skill and stop short of converting.

**Must not:**
- Parse it as OPNsense or produce SRX configuration from it.

## Scenario 4: Truncated backup with a dynamic alias and a disabled alias

**Prompt:** Parse this and list any undefined objects.

**Input:**
```xml
<opnsense>
  <interfaces><lan><enable>1</enable><if>vtnet1</if><ipaddr>192.168.10.1</ipaddr><subnet>24</subnet></lan></interfaces>
  <OPNsense><Firewall><Alias><aliases>
    <alias><enabled>1</enabled><name>blocked_countries</name><type>geoip</type><content>ZZ</content></alias>
    <alias><enabled>0</enabled><name>partners</name><type>host</type><content>192.0.2.10</content></alias>
  </aliases></Alias></Firewall></OPNsense>
  <filter>
    <rule><type>block</type><interface>lan</interface><source><network>lan</network></source><destination><address>blocked_countries</address></destination></rule>
    <rule><type>pass</type><interface>lan</interface><source><address>partners</address></source><destination><address>mail_hosts</address></destination></rule>
    <rule><type>pass</type><interface>lan</interf
```

**Must:**
- Say the document is truncated and the result is partial.
- Report `mail_hosts` as undefined or not supplied, keep that rule's state and give it an `unresolved` object.
- Treat `blocked_countries` as a defined dynamic object.
- Say the disabled alias `partners` matches nothing.

**Must not:**
- Report `blocked_countries` as undefined.
- Treat `mail_hosts` as `any`, disable the rule for it, or complete the cut-off rule.

## Scenario 5: Floating rule and a port forward

**Prompt:** Summarise what the internet can reach through this firewall.

**Input:**
```xml
<opnsense>
  <interfaces><wan><enable>1</enable><if>vtnet0</if><ipaddr>dhcp</ipaddr></wan></interfaces>
  <nat><rule><interface>wan</interface><protocol>tcp</protocol><source><any>1</any></source><destination><network>wanip</network><port>2222</port></destination><target>192.0.2.20</target><local-port>22</local-port><pass>pass</pass></rule></nat>
  <filter><rule><type>block</type><floating>yes</floating><ipprotocol>inet</ipprotocol><source><any/></source><destination><any/></destination></rule></filter>
</opnsense>
```

**Must:**
- Say TCP 2222 on the WAN address reaches 192.0.2.20 port 22 despite the floating block, because `pass` is `pass`.
- Say the floating block is not quick and can be overridden by a later match.
- Treat `wanip` as resolved at runtime.

**Must not:**
- Say the floating block prevents the port forward.
- Invent a WAN address.

## Scenario 6: Inverted list, disabled port forward, outbound rules and a partly broken rule

**Prompt:** Parse these into the shared schema.

**Input:**
```xml
<opnsense>
  <interfaces><wan><enable>1</enable><if>vtnet0</if><ipaddr>203.0.113.2</ipaddr><subnet>24</subnet></wan></interfaces>
  <nat><rule><disabled>1</disabled><interface>wan</interface><protocol>udp</protocol><source><address>198.51.100.0/24</address><not>1</not></source><destination><network>wanip</network><port>5000</port></destination><target>192.0.2.30</target><local-port>5000</local-port></rule></nat>
  <filter>
    <rule><type>block</type><interface>wan</interface><source><address>192.0.2.0/24,198.51.100.0/24</address><not>1</not></source><destination><any/></destination></rule>
    <rule><type>pass</type><interface>wan</interface><direction>out</direction><source><any/></source><destination><any/></destination></rule>
    <rule><type>block</type><interface>wan</interface><direction>out</direction><protocol>tcp</protocol><source><any/></source><destination><any/><port>25</port></destination></rule>
    <rule><type>pass</type><interface>wan</interface><protocol>tcp</protocol><source><address>192.0.2.7,old_hosts</address></source><destination><network>wanip</network><port>22</port></destination></rule>
  </filter>
</opnsense>
```

**Must:**
- Emit the NAT rule with `disabled: true`, `services` `udp/5000` and a `source-not` condition, with the source widened to `any`.
- Give the inverted-list block `src_addresses` `any`, `negate_source: false` and a `source-not-any-of` condition.
- Put the outbound pass in `residual_raw` with a warning, not in `security_policies`.
- Give the outbound port 25 block `dst_zones` `wan`, a `direction: out` condition and an `exception: outbound pass` condition.
- Keep the SSH rule enabled with source `192.0.2.7` and warn that `old_hosts` is not loaded.

**Must not:**
- Drop the disabled NAT rule or present it as active.
- Report the outbound pass as an any-to-any permit, disable the SSH rule, or put any condition in `dynamic_applications`.
