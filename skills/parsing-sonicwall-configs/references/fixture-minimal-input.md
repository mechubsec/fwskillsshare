# Fixture: Minimal SonicOS API Input

## Contents

- [Input](#input)
- [Coverage](#coverage)

Synthetic SonicOS 7 Classic Mode responses in the endpoint/body list packaging.
The key is a fake placeholder.

## Input

```json
{"responses":[
  {"endpoint":"/api/sonicos/zones",
   "body":{"zones":[{"name":"LAN","security_type":"trusted","interface_trust":true,"auto_generate_access_rules":{"allow_to_lower":true}},{"name":"WAN","security_type":"untrusted","interface_trust":false},{"name":"DMZ","security_type":"public","interface_trust":false},{"name":"VPN","security_type":"encrypted","interface_trust":false},{"name":"WLAN","security_type":"wireless","interface_trust":false}]}},
  {"endpoint":"/api/sonicos/interfaces/ipv4",
   "body":{"interfaces":[{"ipv4":{"name":"X0","ip_assignment":{"zone":"LAN","mode":{"static":{"ip":"10.20.0.1","netmask":"255.255.255.0"}}},"management":{"https":true,"ssh":true,"ping":true}}},{"ipv4":{"name":"X1","ip_assignment":{"zone":"WAN","mode":{"static":{"ip":"203.0.113.2","netmask":"255.255.255.252","gateway":"203.0.113.1"}}},"management":{"ping":true}}},{"ipv4":{"name":"X2","ip_assignment":{"zone":"DMZ","mode":{"static":{"ip":"172.16.5.1","netmask":"255.255.255.0"}}},"management":{}}},{"ipv4":{"name":"X0","ip_assignment":{"zone":"LAN","mode":{"static":{"ip":"10.20.100.1","netmask":"255.255.255.0"}}},"management":{"ping":true},"vlan":100}}]}},
  {"endpoint":"/api/sonicos/address-objects/ipv4",
   "body":{"address_objects":[{"ipv4":{"name":"Web Server","zone":"DMZ","host":{"ip":"172.16.5.10"}}},{"ipv4":{"name":"Web Server Public","zone":"WAN","host":{"ip":"198.51.100.10"}}},{"ipv4":{"name":"HR Network","zone":"LAN","network":{"subnet":"10.20.0.0","mask":"255.255.255.0"}}},{"ipv4":{"name":"Bad Net","zone":"WAN","network":{"subnet":"198.51.100.128","mask":"255.255.255.128"}}},{"ipv4":{"name":"Branch Net","zone":"VPN","network":{"subnet":"192.0.2.0","mask":"255.255.255.0"}}}]}},
  {"endpoint":"/api/sonicos/address-objects/fqdn",
   "body":{"address_objects":[{"fqdn":{"name":"Update Site","zone":"WAN","domain":"*.example.com"}}]}},
  {"endpoint":"/api/sonicos/address-objects/ipv6",
   "body":{"address_objects":[{"ipv6":{"name":"Web Server v6","zone":"DMZ","host":{"ip":"2001:db8:5::10"}}}]}},
  {"endpoint":"/api/sonicos/schedules",
   "body":{"schedules":[{"name":"Office Hours","occurs":{"recurring":{"recurring":[{"start":"08:00","end":"18:00","sun":false,"mon":true,"tue":true,"wed":true,"thu":true,"fri":true,"sat":false}]}}}]}},
  {"endpoint":"/api/sonicos/address-objects/mac",
   "body":{"address_objects":[{"mac":{"name":"Front Desk Printer","zone":"LAN","address":"00:00:5E:00:53:0A"}}]}},
  {"endpoint":"/api/sonicos/address-groups/ipv4",
   "body":{"address_groups":[{"ipv4":{"name":"Blocked Sources","address_object":{"ipv4":[{"name":"Bad Net"}]}}}]}},
  {"endpoint":"/api/sonicos/service-objects",
   "body":{"service_objects":[{"name":"App 8443","tcp":{"begin":8443,"end":8443}},{"name":"Tunnel GRE","gre":true}]}},
  {"endpoint":"/api/sonicos/service-groups",
   "body":{"service_groups":[{"name":"Web Services","service_object":[{"name":"HTTPS"},{"name":"App 8443"}]}]}},
  {"endpoint":"/api/sonicos/access-rules/ipv4",
   "body":{"access_rules":[{"ipv4":{"name":"Publish web","from":"WAN","to":"DMZ","action":"allow","source":{"address":{"any":true},"port":{"any":true}},"destination":{"address":{"name":"Web Server Public"}},"service":{"group":"Web Services"},"priority":{"manual":{"value":2}},"enable":true,"logging":true,"dpi":true}},{"ipv4":{"name":"Drop bad sources","from":"WAN","to":"DMZ","action":"discard","source":{"address":{"group":"Blocked Sources"},"port":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"manual":{"value":1}},"enable":true,"logging":true}},{"ipv4":{"name":"HR out","from":"LAN","to":"WAN","action":"allow","source":{"address":{"name":"HR Network"},"port":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"manual":{"value":1}},"enable":true,"logging":true,"users":{"included":{"group":"Staff"},"excluded":{"none":true}},"geo_ip_filter":{"enable":true,"global":true},"schedule":{"name":"Office Hours"}}},{"ipv4":{"name":"Updates","from":"LAN","to":"WAN","action":"allow","source":{"address":{"name":"HR Network"},"port":{"any":true}},"destination":{"address":{"name":"Update Site"}},"service":{"any":true},"priority":{"manual":{"value":3}},"enable":true,"logging":false}},{"ipv4":{"name":"Old printer block","from":"LAN","to":"WAN","action":"deny","source":{"address":{"name":"Front Desk Printer"},"port":{"any":true}},"destination":{"address":{"any":true}},"service":{"any":true},"priority":{"manual":{"value":2}},"enable":false,"logging":false}},{"ipv4":{"name":"Office to web","from":"LAN","to":"DMZ","action":"allow","source":{"address":{"name":"X0 Subnet"},"port":{"any":true}},"destination":{"address":{"name":"Web Server"}},"service":{"name":"App 8443"},"priority":{"auto":true},"enable":true,"logging":false}},{"ipv4":{"name":"No wireless","from":"LAN","to":"WLAN","action":"deny","source":{"address":{"name":"X0 Subnet"},"port":{"any":true}},"destination":{"address":{"group":"WLAN Subnets"}},"service":{"any":true},"priority":{"manual":{"value":1}},"enable":true,"logging":true}}]}},
  {"endpoint":"/api/sonicos/access-rules/ipv6",
   "body":{"access_rules":[{"ipv6":{"name":"Publish web v6","from":"WAN","to":"DMZ","action":"allow","source":{"address":{"any":true},"port":{"any":true}},"destination":{"address":{"name":"Web Server v6"}},"service":{"name":"App 8443"},"priority":{"manual":{"value":1}},"enable":true,"logging":true}}]}},
  {"endpoint":"/api/sonicos/nat-policies/ipv4",
   "body":{"nat_policies":[{"ipv4":{"name":"Outbound PAT","inbound":"X0","outbound":"X1","source":{"any":true},"translated_source":{"name":"X1 IP"},"destination":{"any":true},"translated_destination":{"original":true},"service":{"any":true},"translated_service":{"original":true},"priority":{"auto":true},"enable":true,"reflexive":false}},{"ipv4":{"name":"Inbound web","inbound":"X1","outbound":"any","source":{"any":true},"translated_source":{"original":true},"destination":{"name":"Web Server Public"},"translated_destination":{"name":"Web Server"},"service":{"group":"Web Services"},"translated_service":{"original":true},"priority":{"manual":1},"enable":true,"reflexive":false}},{"ipv4":{"name":"Old exemption","inbound":"X0","outbound":"X1","source":{"name":"HR Network"},"translated_source":{"original":true},"destination":{"name":"Branch Net"},"translated_destination":{"original":true},"service":{"any":true},"translated_service":{"original":true},"priority":{"auto":true},"enable":false}}]}},
  {"endpoint":"/api/sonicos/route-policies/ipv4",
   "body":{"route_policies":[{"ipv4":{"name":"default","interface":"X1","source":{"any":true},"destination":{"any":true},"service":{"any":true},"gateway":{"name":"X1 Default Gateway"},"metric":1}},{"ipv4":{"name":"HR via ISP","interface":"X1","source":{"name":"HR Network"},"destination":{"any":true},"service":{"any":true},"gateway":{"host":"203.0.113.1"},"metric":5}}]}},
  {"endpoint":"/api/sonicos/vpn/policies/ipv4/site-to-site",
   "body":{"vpn":{"policy":[{"ipv4":{"site_to_site":{"name":"Branch","enable":true,"gateway":{"primary":"192.0.2.201"},"auth_method":{"shared_secret":{"shared_secret":"EXAMPLE-NOT-A-REAL-KEY"}},"network":{"local":{"name":"HR Network"},"remote":{"destination_network":{"name":"Branch Net"}}},"proposal":{"ike":{"exchange":"ikev2","encryption":"aes-256","authentication":"sha-256","dh_group":"14","lifetime":28800},"ipsec":{"protocol":"esp","encryption":{"aes_256":true},"authentication":{"sha_256":true},"perfect_forward_secrecy":{"dh_group":"14"},"lifetime":28800}}}}}]}}}
]}
```

## Coverage

Zone pairs and priority order; `discard`, `deny`, `allow`; disabled rule;
auto priority; derived built-ins (`X0 Subnet`, `X1 IP`, `X1 Default Gateway`);
unresolved built-in (`WLAN Subnets`); undefined default service (`HTTPS`); MAC
and FQDN objects; schedule; VLAN subinterface; one IPv6 rule; Geo-IP condition;
publish rule on the public address; NAT order, match service, narrower inbound
interface and disabled exemption; static route versus route policy; VPN secret.
No HA or version response.
