# Minimal OPNsense Fixture

Synthetic `config.xml`. Documentation and private addresses only; the password
value is a placeholder.

```xml
<?xml version="1.0"?>
<opnsense>
  <system>
    <hostname>fw-example</hostname>
    <domain>example.com</domain>
    <user>
      <name>root</name>
      <password>PLACEHOLDER-NOT-A-HASH</password>
    </user>
    <webgui>
      <protocol>https</protocol>
    </webgui>
  </system>
  <interfaces>
    <wan>
      <enable>1</enable>
      <if>vtnet0</if>
      <descr>WAN</descr>
      <ipaddr>203.0.113.2</ipaddr>
      <subnet>24</subnet>
      <blockpriv>1</blockpriv>
      <blockbogons>1</blockbogons>
    </wan>
    <lan>
      <enable>1</enable>
      <if>vtnet1</if>
      <descr>LAN</descr>
      <ipaddr>192.168.10.1</ipaddr>
      <subnet>24</subnet>
    </lan>
    <opt1>
      <enable>1</enable>
      <if>vtnet2</if>
      <descr>DMZ</descr>
      <ipaddr>192.168.20.1</ipaddr>
      <subnet>24</subnet>
    </opt1>
    <opt2>
      <if>vtnet3</if>
      <descr>SPARE</descr>
      <ipaddr>192.168.30.1</ipaddr>
      <subnet>24</subnet>
      <blockbogons>1</blockbogons>
    </opt2>
    <INSIDE>
      <enable>1</enable>
      <if>INSIDE</if>
      <descr>INSIDE</descr>
      <virtual>1</virtual>
      <type>group</type>
    </INSIDE>
  </interfaces>
  <ifgroups>
    <ifgroupentry>
      <ifname>INSIDE</ifname>
      <members>lan,opt1</members>
      <sequence>0</sequence>
    </ifgroupentry>
  </ifgroups>
  <nat>
    <outbound>
      <mode>automatic</mode>
    </outbound>
    <rule>
      <sequence>1</sequence>
      <interface>wan</interface>
      <ipprotocol>inet</ipprotocol>
      <protocol>tcp</protocol>
      <source>
        <any>1</any>
      </source>
      <destination>
        <network>wanip</network>
        <port>8443</port>
      </destination>
      <target>web_server</target>
      <local-port>443</local-port>
      <pass>rule</pass>
      <descr>Publish web server</descr>
    </rule>
  </nat>
  <filter>
    <rule>
      <type>pass</type>
      <interface>lan</interface>
      <ipprotocol>inet</ipprotocol>
      <source>
        <network>lan</network>
      </source>
      <destination>
        <any/>
      </destination>
      <descr>Allow LAN out</descr>
    </rule>
    <rule>
      <type>pass</type>
      <interface>wan</interface>
      <ipprotocol>inet</ipprotocol>
      <protocol>tcp</protocol>
      <disabled>1</disabled>
      <source>
        <any/>
      </source>
      <destination>
        <address>web_server</address>
        <port>web_ports</port>
      </destination>
      <descr>Old direct web access</descr>
    </rule>
  </filter>
  <OPNsense>
    <Firewall>
      <Alias>
        <aliases>
          <alias uuid="00000000-0000-4000-8000-000000000001">
            <enabled>1</enabled>
            <name>web_server</name>
            <type>host</type>
            <content>192.168.10.20</content>
          </alias>
          <alias uuid="00000000-0000-4000-8000-000000000002">
            <enabled>1</enabled>
            <name>web_ports</name>
            <type>port</type>
            <content>80
443</content>
          </alias>
        </aliases>
      </Alias>
      <Filter>
        <rules>
          <rule uuid="00000000-0000-4000-8000-000000000101">
            <enabled>1</enabled>
            <sequence>100</sequence>
            <action>block</action>
            <quick>0</quick>
            <interface>lan</interface>
            <direction>in</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>TCP</protocol>
            <source_net>lan</source_net>
            <destination_net>any</destination_net>
            <destination_port>25</destination_port>
            <log>1</log>
            <description>Block outbound SMTP</description>
          </rule>
          <rule uuid="00000000-0000-4000-8000-000000000102">
            <enabled>1</enabled>
            <sequence>200</sequence>
            <action>reject</action>
            <quick>1</quick>
            <interface>lan</interface>
            <direction>in</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>any</protocol>
            <source_net>lan</source_net>
            <destination_net>198.51.100.0/24,retired_hosts</destination_net>
            <description>Reject partner range</description>
          </rule>
          <rule uuid="00000000-0000-4000-8000-000000000103">
            <enabled>1</enabled>
            <sequence>300</sequence>
            <action>block</action>
            <quick>1</quick>
            <interface>wan</interface>
            <direction>out</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>TCP</protocol>
            <source_net>any</source_net>
            <destination_net>any</destination_net>
            <destination_port>445</destination_port>
            <description>Block SMB egress</description>
          </rule>
          <rule uuid="00000000-0000-4000-8000-000000000104">
            <enabled>1</enabled>
            <sequence>400</sequence>
            <action>block</action>
            <quick>1</quick>
            <interface>INSIDE</interface>
            <direction>in</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>TCP</protocol>
            <source_net>any</source_net>
            <destination_net>any</destination_net>
            <destination_port>23</destination_port>
            <description>Block telnet from inside</description>
          </rule>
          <rule uuid="00000000-0000-4000-8000-000000000105">
            <enabled>1</enabled>
            <sequence>500</sequence>
            <action>pass</action>
            <quick>0</quick>
            <interface>lan,opt1,opt2</interface>
            <direction>in</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>UDP</protocol>
            <source_net>any</source_net>
            <destination_net>any</destination_net>
            <destination_port>123</destination_port>
            <description>Floating NTP</description>
          </rule>
          <rule uuid="00000000-0000-4000-8000-000000000106">
            <enabled>1</enabled>
            <sequence>250</sequence>
            <action>pass</action>
            <quick>1</quick>
            <interface>wan</interface>
            <direction>out</direction>
            <ipprotocol>inet</ipprotocol>
            <protocol>TCP</protocol>
            <source_net>any</source_net>
            <destination_net>192.0.2.9</destination_net>
            <destination_port>445</destination_port>
            <description>Allow archive SMB egress</description>
          </rule>
        </rules>
      </Filter>
    </Firewall>
    <Gateways>
      <gateway_item uuid="00000000-0000-4000-8000-000000000201">
        <name>WAN_GW</name>
        <interface>wan</interface>
        <ipprotocol>inet</ipprotocol>
        <gateway>203.0.113.1</gateway>
        <defaultgw>1</defaultgw>
      </gateway_item>
    </Gateways>
  </OPNsense>
</opnsense>
```
