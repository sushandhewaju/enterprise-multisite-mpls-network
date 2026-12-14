# Verification

Run in this order: switching, OSPF, LDP, BGP, VRF, end to end.

**Sample outputs on this page are illustrative. They were not collected from a Cisco device.** Label numbers and timers will differ.

## Commands
| Command (where) | Why | Success | Failure suggests | Next step |
|---|---|---|---|---|
| `show ip interface brief` (all) | Interface state | up/up with planned IP | Shutdown or cabling | `no shutdown`, check ports |
| `show running-config` (all) | Confirm what is applied | Matches `configs/` | Lines rejected on paste | Compare and reapply |
| `show vlan brief` (switches) | VLANs and access ports | VLANs active, ports listed | VLAN not created | Create VLAN, assign port |
| `show interfaces trunk` | Trunk state | Trunking; VLANs allowed and forwarding | Mode or allowed-list error | Fix both ends |
| `show spanning-tree` | Loop prevention | CORE-SW1 is root | Wrong priority, blocked port | Check root and BPDU guard |
| `show mac address-table` | L2 learning | Host MAC in right VLAN | Host silent or wrong VLAN | Ping, check port |
| `show port-security` | Violations | Count 0 | Extra MAC seen | Identify device |
| `show ip ospf neighbor` (PE, P) | Adjacency | FULL | Area, timers, MTU, passive | `show ip ospf interface` |
| `show ip ospf database` | LSDB | Three router LSAs | Missing router | Trace the missing adjacency |
| `show ip route ospf` | Installed routes | Other loopbacks present | Not advertised | Check `ip ospf 100 area 0` |
| `show ip protocols` | Router ID, passive interfaces | As designed | Wrong ID | Set ID, `clear ip ospf process` |
| `show mpls interfaces` | MPLS enabled | Core links, Operational yes | `mpls ip` missing | Add it |
| `show mpls ldp neighbor` | LDP session | State Oper | Loopback unreachable, TCP 646 blocked | Ping from Loopback0 |
| `show mpls ldp bindings` | Labels learned | Local and remote per loopback | Session down | Check neighbour |
| `show mpls forwarding-table` | LFIB | Swap or pop entries | No labels | Check LDP and routes |
| `show ip cef <prefix> detail` | Actual forwarding | Label stack shown | No label | Check LFIB |
| `show bgp summary` | IPv4 sessions (empty on PE by design) | CE shows a prefix count | Idle/Active | Ping peer, check AS |
| `show bgp vpnv4 unicast all summary` (PE) | VPN sessions | A number under PfxRcd | Idle/Active | Loopback reachability, activation |
| `show bgp vpnv4 unicast all` | VPN routes and RDs | Routes under 65000:101 and :201 | Missing routes | Check CE and RT |
| `show ip bgp vpnv4 vrf ENTERPRISE-CUSTOMER` | Routes in this VPN | All site prefixes | Import mismatch | `show vrf detail` |
| `show ip vrf` | VRF and interfaces | CE links listed | Interface not in VRF | `vrf forwarding`, re-add IP |
| `show ip route vrf ENTERPRISE-CUSTOMER` | Customer table | B routes for all sites | RT, filter or next hop | Follow route hop by hop |
| `show ip route` (CE) | Customer routes | Other sites as B | eBGP or filter | `show ip bgp neighbors ... advertised-routes` |
| `show access-lists` | ACL hits | Counters rise on expected lines | Hits on deny | Review order |

## Illustrative outputs
```
PE1# show mpls ldp neighbor
    Peer LDP Ident: 10.255.0.2:0; Local LDP Ident 10.255.0.1:0
        TCP connection: 10.255.0.2.xxxxx - 10.255.0.1.646
        State: Oper; Msgs sent/rcvd: 24/25; Downstream
```
Peer/local ident = LDP router IDs. State Oper = session up. Downstream = unsolicited label advertisement.

```
PE1# show mpls forwarding-table
Local  Outgoing   Prefix          Bytes Label   Outgoing   Next Hop
Label  Label      or Tunnel Id    Switched      interface
16     Pop Label  10.255.0.2/32   0             Gi0/0      10.0.0.1
17     17         10.255.0.3/32   0             Gi0/0      10.0.0.1
```
Local = label this router advertised. Outgoing = label it sends (Pop = next router is the egress). Prefix = FEC. Bytes = traffic switched.

```
PE1# show ip cef vrf ENTERPRISE-CUSTOMER 192.168.130.0
192.168.130.0/24
  nexthop 10.0.0.1 GigabitEthernet0/0 label 17 22
```
17 = transport label, 22 = VPN label.

```
PE1# show ip ospf neighbor
Neighbor ID   Pri  State    Dead Time  Address    Interface
10.255.0.2      0  FULL/ -  00:00:35   10.0.0.1   GigabitEthernet0/0
```
Neighbor ID = router ID. FULL/- = databases synchronised, no DR on point-to-point. Dead Time resets with each hello.

```
P1# show mpls interfaces
Interface            IP         Tunnel  BGP  Static  Operational
GigabitEthernet0/0   Yes (ldp)  No      No   No      Yes
GigabitEthernet0/1   Yes (ldp)  No      No   No      Yes
```
IP = labelling enabled and by which protocol. Operational = able to forward labelled packets.

```
PE1# show mpls ldp bindings 10.255.0.3 32
  lib entry: 10.255.0.3/32, rev 10
        local binding:  label: 18
        remote binding: lsr: 10.255.0.2:0, label: 17
```
Local = label PE1 offers. Remote = label PE1 uses when sending via that neighbour.

```
PE1# show bgp vpnv4 unicast all summary
Neighbor     V    AS  MsgRcvd MsgSent TblVer InQ OutQ Up/Down  State/PfxRcd
10.255.0.3   4 65000       21      19      9   0    0 00:12:04        10
```
A number in State/PfxRcd means established. A word such as Idle or Active means it is not.

```
PE1# show ip route vrf ENTERPRISE-CUSTOMER
B     192.168.130.0/24 [200/0] via 10.255.0.3, 00:10:11
B     192.168.10.0/24 [20/0] via 10.1.0.1, 00:11:30
```
[200/0] = iBGP from the remote PE. [20/0] = eBGP from the local CE.

## DHCP and DNS tests
| From | Action | Expected |
|---|---|---|
| PC-BR1 | `ip dhcp` | Address 192.168.130.100-200, gateway .1 |
| Linux client | `dig @192.168.50.10 server1.lab.local` | 192.168.50.10 |
| SERVER1 | `journalctl -u dnsmasq` | DISCOVER, OFFER, REQUEST, ACK |

## Connectivity tests
| # | From | Test | Expected |
|---|---|---|---|
| 1 | PC-HO-IT | `ping 192.168.50.10` | Success |
| 2 | PC-HO-USER | ping PC-BR1's DHCP address | Success |
| 3 | PC-HO-USER | ping PC-BR2's DHCP address | Success |
| 4 | PC-BR1 | `ping 192.168.50.10` | Success |
| 5 | PC-BR2 | `ping 192.168.50.10` | Success |
| 6 | PC-BR1 | ping PC-BR2 | Success (switched locally in PE2's VRF) |
| 7 | CCTV-HO | ping PC-HO-IT | Fail |
| 8 | CCTV-HO | `ping 192.168.50.10` | Success |
| 9 | PC-HO-USER | `ping 192.168.10.2` | Fail |
| 10 | PC-BR1 | `ping 192.168.10.2` | Fail |
| 11 | PC-HO-IT | `ssh netadmin@192.168.10.2` (from a real SSH host) | Success |

VPCS cannot run SSH; use a Linux VM for test 11. After tests 7, 9 and 10, check deny counters.
