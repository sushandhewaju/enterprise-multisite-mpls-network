# Screenshot checklist
No screenshots yet: the lab has not been run on Cisco images. Real text output from the FRRouting test is in [lab evidence](../docs/lab-evidence.md). Add only genuine captures and hide any secrets.

| File | Device and command |
|---|---|
| 01-topology.png | GNS3/EVE-NG canvas with nodes running |
| 02-ospf.png | P1: `show ip ospf neighbor` |
| 03-ldp.png | P1: `show mpls ldp neighbor` |
| 04-lfib.png | P1: `show mpls forwarding-table` |
| 05-vpnv4.png | PE1: `show bgp vpnv4 unicast all summary` |
| 06-vrf.png | PE1: `show ip route vrf ENTERPRISE-CUSTOMER` |
| 07-ping.png | PC-HO-USER: ping PC-BR1 |
| 08-vlan.png | ACCESS-SW1: `show vlan brief` |
| 09-trunk.png | CORE-SW1: `show interfaces trunk` |
