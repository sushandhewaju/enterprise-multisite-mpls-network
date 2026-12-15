# Enterprise Multi-Site MPLS L3VPN Network

## Introduction
A network engineering lab connecting a Head Office and two branches across a service provider MPLS Layer 3 VPN.

| Verification | Status |
|---|---|
| Static and ACL checks | 65/65 pass |
| OSPF, LDP, VPNv4, VRF, end-to-end pings | Pass on **FRRouting** ([evidence](docs/lab-evidence.md)) |
| Cisco IOS configs, switching, ACLs, DHCP on devices | **Not yet tested** |

## Objectives
- Deliver private site-to-site connectivity with MPLS L3VPN
- Segment staff, IT, camera, server and management traffic
- Provide central DHCP and DNS
- Document verification and troubleshooting

## Business scenario
A fictional organisation with central services at Head Office and two branches buys an L3VPN. The provider core carries the traffic without knowing customer routes.

## Network architecture
Customer sites (CE routers and switches) attach to provider edge routers PE1 and PE2, joined through core router P1 (AS 65000). More in [design](docs/design.md).

## Topology diagram
![Topology](diagrams/topology.png)

Editable: [draw.io](diagrams/topology.drawio) · [Mermaid](diagrams/topology.mmd)

## Technology stack
Cisco IOS syntax, 802.1Q, Rapid PVST+, OSPF, LDP, MP-BGP VPNv4, VRF, eBGP, ACLs, SSH, dnsmasq, Python, FRRouting, QEMU.

## Device inventory
| Role | Devices |
|---|---|
| Provider | PE1, P1, PE2 |
| Customer edge | CE-HO, CE-BR1, CE-BR2 |
| Switches | CORE-SW1 (L3), ACCESS-SW1, ACCESS-SW2, ACCESS-SW3 |
| Endpoints | SERVER1, PC-HO-IT, PC-HO-USER, CCTV-HO, PC-BR1, BR1-SERVER, PC-BR2, BR2-SERVER |

## IP addressing summary
| Scope | Range |
|---|---|
| Head Office | 192.168.10-50.0/24 |
| Branch 1 | 192.168.110, 130, 150.0/24 |
| Branch 2 | 192.168.210, 230, 250.0/24 |
| Provider core / PE-CE | 10.0.0.x/31, 10.1.0.x/31 |
| Loopbacks | 10.255.0.x (provider), 10.255.1.x (CE) |

[Full tables](docs/addressing.md)

## VLAN design
| ID | Name | Use |
|---|---|---|
| 10 | MANAGEMENT | Device management |
| 20 | IT | Administrators |
| 30 | USERS | Staff |
| 40 | CCTV | Cameras |
| 50 | SERVERS | Services |
| 999 | NATIVE_UNUSED | Native and parked ports |

## OSPF design
Process 100, single area 0, Loopback0 router IDs, point-to-point core links, passive by default.

## MPLS design
LDP on core links only, Loopback0 router IDs, penultimate hop popping at P1.

## MP-BGP and VRF design
iBGP VPNv4 between PE loopbacks. VRF `ENTERPRISE-CUSTOMER`, RT 65000:100, RD 65000:101 and 65000:201. eBGP to CEs: AS 65101, 65102, 65103.

## Security design
Inbound ACLs per VLAN, SSH only with VTY source limits, port security, BPDU guard, unused ports shut, PE prefix filters. [Policy and hardening advice](docs/design.md).

## Configuration structure
```
configs/{provider,head-office,branch1,branch2,server}
diagrams/  docs/  scripts/  validation/  screenshots/
```

## Lab implementation
Follow the [GNS3 / EVE-NG guide](docs/implementation-guide.md). Replace secret placeholders and never commit real ones. [Commands explained](docs/commands-explained.md).

```bash
python3 scripts/validate.py
sudo validation/frr-l3vpn-test/build-and-run.sh   # Ubuntu 24.04
```

## Verification commands
```
show ip ospf neighbor
show mpls ldp neighbor
show mpls forwarding-table
show bgp vpnv4 unicast all summary
show ip route vrf ENTERPRISE-CUSTOMER
```
[Full guide](docs/verification.md)

## Troubleshooting examples
| Symptom | First check |
|---|---|
| LDP down, OSPF up | `show mpls interfaces` |
| VPN routes not in VRF | Route-target import |
| VLAN lost its gateway | `show interfaces trunk` |

[Twelve scenarios](docs/troubleshooting.md) · [Interview preparation](docs/interview-preparation.md)

## Screenshots
No Cisco screenshots yet. [Real FRRouting output](docs/lab-evidence.md) · [capture checklist](screenshots/README.md)

## Limitations
No redundancy, one customer VRF, stateless ACLs, no internet access, QoS, AAA or CoPP. Cisco configurations are untested.

## Future improvements
Second VRF with overlapping addresses, redundant core with BFD, dual-homed CE, TACACS+, CoPP, QoS, Ansible.

## Learning outcomes
Separating underlay from overlay, controlling VPN routes, writing ACLs that allow return traffic, and fault-finding layer by layer.
