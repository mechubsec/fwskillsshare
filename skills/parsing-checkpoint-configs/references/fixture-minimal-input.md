# Fixture: Minimal Check Point Input

## Contents

- [Coverage](#coverage)
- [Management API responses](#management-api-responses)
- [Gaia clish](#gaia-clish)

## Coverage

Synthetic. One ordered layer with a section, an inline layer without a cleanup
rule, a negated destination, a VPN-community rule that must fail closed,
automatic static and hide NAT, a port-restricted manual NAT rule the schema
cannot hold, one implied rule, and an SNMP community that must not be copied.
UIDs are shortened for reading.

## Management API responses

Keyed envelope (command name to response or list of responses):

```json
{
 "show-package": {
  "name": "Lab-Policy",
  "access": true,
  "nat-policy": true,
  "access-layers": [{"uid": "u-layer-net", "name": "Network"}]
 },
 "show-access-rulebase": [
  {
   "uid": "u-layer-net",
   "name": "Network",
   "from": 1,
   "to": 4,
   "total": 4,
   "rulebase": [
    {
     "uid": "s-1",
     "type": "access-section",
     "name": "Perimeter",
     "from": 1,
     "to": 4,
     "rulebase": [
      {
       "uid": "r-to-dmz",
       "type": "access-rule",
       "rule-number": 1,
       "name": "To DMZ",
       "enabled": true,
       "source": ["u-any"],
       "source-negate": false,
       "destination": ["u-dmz"],
       "destination-negate": false,
       "service": ["u-any"],
       "service-negate": false,
       "vpn": ["u-any"],
       "content": ["u-any"],
       "time": ["u-any"],
       "action": "u-inner",
       "track": {"type": "u-none"},
       "install-on": ["u-targets"],
       "comments": "",
       "inline-layer": "u-layer-dmz"
      },
      {
       "uid": "r-outbound-web",
       "type": "access-rule",
       "rule-number": 2,
       "name": "Outbound web",
       "enabled": true,
       "source": ["u-lan"],
       "source-negate": false,
       "destination": ["u-dmz"],
       "destination-negate": true,
       "service": ["u-https"],
       "service-negate": false,
       "vpn": ["u-any"],
       "content": ["u-any"],
       "time": ["u-any"],
       "action": "u-accept",
       "track": {"type": "u-log"},
       "install-on": ["u-targets"],
       "comments": "LAN to Internet"
      },
      {
       "uid": "r-branch-access",
       "type": "access-rule",
       "rule-number": 3,
       "name": "Branch access",
       "enabled": true,
       "source": ["u-lan"],
       "source-negate": false,
       "destination": ["u-any"],
       "destination-negate": false,
       "service": ["u-any"],
       "service-negate": false,
       "vpn": ["u-vpn"],
       "content": ["u-any"],
       "time": ["u-any"],
       "action": "u-accept",
       "track": {"type": "u-log"},
       "install-on": ["u-targets"],
       "comments": ""
      },
      {
       "uid": "r-cleanup",
       "type": "access-rule",
       "rule-number": 4,
       "name": "Cleanup",
       "enabled": true,
       "source": ["u-any"],
       "source-negate": false,
       "destination": ["u-any"],
       "destination-negate": false,
       "service": ["u-any"],
       "service-negate": false,
       "vpn": ["u-any"],
       "content": ["u-any"],
       "time": ["u-any"],
       "action": "u-drop",
       "track": {"type": "u-log"},
       "install-on": ["u-targets"],
       "comments": ""
      }
     ]
    }
   ],
   "objects-dictionary": [
    {"uid": "u-any", "name": "Any", "type": "CpmiAnyObject"},
    {"uid": "u-accept", "name": "Accept", "type": "RulebaseAction"},
    {"uid": "u-drop", "name": "Drop", "type": "RulebaseAction"},
    {"uid": "u-inner", "name": "Inner Layer", "type": "Global"},
    {"uid": "u-log", "name": "Log", "type": "Track"},
    {"uid": "u-none", "name": "None", "type": "Track"},
    {"uid": "u-targets", "name": "Policy Targets", "type": "Global"},
    {
     "uid": "u-lan",
     "name": "LAN-net",
     "type": "network",
     "subnet4": "192.0.2.0",
     "mask-length4": 24,
     "nat-settings": {"auto-rule": true, "method": "hide", "hide-behind": "gateway"}
    },
    {
     "uid": "u-dmz",
     "name": "DMZ-net",
     "type": "network",
     "subnet4": "198.51.100.0",
     "mask-length4": 24
    },
    {"uid": "u-https", "name": "https", "type": "service-tcp", "port": "443"},
    {"uid": "u-vpn", "name": "Branch-Community", "type": "vpn-community-star"},
    {
     "uid": "u-layer-dmz",
     "name": "DMZ-Layer",
     "type": "access-layer",
     "implicit-cleanup-action": "drop"
    },
    {
     "uid": "u-layer-net",
     "name": "Network",
     "type": "access-layer",
     "implicit-cleanup-action": "drop"
    }
   ]
  },
  {
   "uid": "u-layer-dmz",
   "name": "DMZ-Layer",
   "from": 1,
   "to": 2,
   "total": 2,
   "rulebase": [
    {
     "uid": "r-lan-to-dmz-web",
     "type": "access-rule",
     "rule-number": 1,
     "name": "LAN to DMZ web",
     "enabled": true,
     "source": ["u-lan"],
     "source-negate": false,
     "destination": ["u-any"],
     "destination-negate": false,
     "service": ["u-https"],
     "service-negate": false,
     "vpn": ["u-any"],
     "content": ["u-any"],
     "time": ["u-any"],
     "action": "u-accept",
     "track": {"type": "u-log"},
     "install-on": ["u-targets"],
     "comments": ""
    },
    {
     "uid": "r-admin-ssh",
     "type": "access-rule",
     "rule-number": 2,
     "name": "Admin SSH",
     "enabled": true,
     "source": ["u-any"],
     "source-negate": false,
     "destination": ["u-web"],
     "destination-negate": false,
     "service": ["u-ssh"],
     "service-negate": false,
     "vpn": ["u-any"],
     "content": ["u-any"],
     "time": ["u-any"],
     "action": "u-accept",
     "track": {"type": "u-none"},
     "install-on": ["u-targets"],
     "comments": ""
    }
   ],
   "objects-dictionary": [
    {"uid": "u-any", "name": "Any", "type": "CpmiAnyObject"},
    {"uid": "u-accept", "name": "Accept", "type": "RulebaseAction"},
    {"uid": "u-log", "name": "Log", "type": "Track"},
    {"uid": "u-none", "name": "None", "type": "Track"},
    {"uid": "u-targets", "name": "Policy Targets", "type": "Global"},
    {
     "uid": "u-lan",
     "name": "LAN-net",
     "type": "network",
     "subnet4": "192.0.2.0",
     "mask-length4": 24,
     "nat-settings": {"auto-rule": true, "method": "hide", "hide-behind": "gateway"}
    },
    {
     "uid": "u-web",
     "name": "web-srv",
     "type": "host",
     "ipv4-address": "198.51.100.10",
     "nat-settings": {"auto-rule": true, "method": "static", "ipv4-address": "203.0.113.10"}
    },
    {"uid": "u-https", "name": "https", "type": "service-tcp", "port": "443"},
    {"uid": "u-ssh", "name": "ssh", "type": "service-tcp", "port": "22"}
   ]
  }
 ],
 "show-nat-rulebase": [
  {
   "uid": "u-natlayer",
   "from": 1,
   "to": 5,
   "total": 5,
   "rulebase": [
    {
     "uid": "n-1",
     "type": "nat-rule",
     "rule-number": 1,
     "enabled": true,
     "auto-generated": false,
     "method": "static",
     "original-source": "u-any",
     "original-destination": "u-pub",
     "original-service": "u-https",
     "translated-source": "u-orig",
     "translated-destination": "u-web",
     "translated-service": "u-alt",
     "install-on": ["u-targets"],
     "name": "alt-port-forward"
    },
    {
     "uid": "ns-1",
     "type": "nat-section",
     "name": "Automatic Generated Rules : Machine Static NAT",
     "rulebase": [
      {
       "uid": "n-2",
       "type": "nat-rule",
       "rule-number": 2,
       "enabled": true,
       "auto-generated": true,
       "method": "static",
       "original-source": "u-web",
       "original-destination": "u-any",
       "original-service": "u-any",
       "translated-source": "u-web",
       "translated-destination": "u-orig",
       "translated-service": "u-orig",
       "install-on": ["u-targets"]
      },
      {
       "uid": "n-3",
       "type": "nat-rule",
       "rule-number": 3,
       "enabled": true,
       "auto-generated": true,
       "method": "static",
       "original-source": "u-any",
       "original-destination": "u-web",
       "original-service": "u-any",
       "translated-source": "u-orig",
       "translated-destination": "u-web",
       "translated-service": "u-orig",
       "install-on": ["u-targets"]
      }
     ]
    },
    {
     "uid": "ns-2",
     "type": "nat-section",
     "name": "Automatic Generated Rules : Network Hide NAT",
     "rulebase": [
      {
       "uid": "n-4",
       "type": "nat-rule",
       "rule-number": 4,
       "enabled": true,
       "auto-generated": true,
       "method": "hide",
       "original-source": "u-lan",
       "original-destination": "u-lan",
       "original-service": "u-any",
       "translated-source": "u-orig",
       "translated-destination": "u-orig",
       "translated-service": "u-orig",
       "install-on": ["u-targets"]
      },
      {
       "uid": "n-5",
       "type": "nat-rule",
       "rule-number": 5,
       "enabled": true,
       "auto-generated": true,
       "method": "hide",
       "original-source": "u-lan",
       "original-destination": "u-any",
       "original-service": "u-any",
       "translated-source": "u-lan",
       "translated-destination": "u-orig",
       "translated-service": "u-orig",
       "install-on": ["u-targets"]
      }
     ]
    }
   ],
   "objects-dictionary": [
    {"uid": "u-any", "name": "Any", "type": "CpmiAnyObject"},
    {"uid": "u-orig", "name": "Original", "type": "Global"},
    {"uid": "u-targets", "name": "Policy Targets", "type": "Global"},
    {
     "uid": "u-lan",
     "name": "LAN-net",
     "type": "network",
     "subnet4": "192.0.2.0",
     "mask-length4": 24,
     "nat-settings": {"auto-rule": true, "method": "hide", "hide-behind": "gateway"}
    },
    {
     "uid": "u-web",
     "name": "web-srv",
     "type": "host",
     "ipv4-address": "198.51.100.10",
     "nat-settings": {"auto-rule": true, "method": "static", "ipv4-address": "203.0.113.10"}
    },
    {"uid": "u-pub", "name": "web-alt-public", "type": "host", "ipv4-address": "203.0.113.11"},
    {"uid": "u-https", "name": "https", "type": "service-tcp", "port": "443"},
    {"uid": "u-alt", "name": "tcp-8443", "type": "service-tcp", "port": "8443"}
   ]
  }
 ],
 "show-global-properties": {
  "firewall": {
   "accept-control-connections": true,
   "accept-control-connections-position": "first",
   "accept-icmp-requests": false
  },
  "nat": {"allow-bi-directional-nat": true}
 }
}
```

## Gaia clish

```
set hostname gw-lab
set interface eth0 ipv4-address 203.0.113.2 mask-length 24
set interface eth0 state on
set interface eth1 ipv4-address 192.0.2.1 mask-length 24
set interface eth1 state on
set interface eth2 ipv4-address 198.51.100.1 mask-length 24
set interface eth2 state on
set static-route default nexthop gateway address 203.0.113.1 on
set snmp community EXAMPLE-NOT-A-REAL-SECRET read-only
```
