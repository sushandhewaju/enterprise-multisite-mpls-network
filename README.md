# Enterprise Multi-Site MPLS L3VPN Network

A network engineering lab: one Head Office and two branches connected across a service provider MPLS Layer 3 VPN, with VLAN segmentation, inter-VLAN routing, ACLs and central DHCP/DNS.

![Topology](diagrams/topology.svg)

## Project status

| Item | Status |
|---|---|
| Device configurations (10) and dnsmasq config | Written |
| Static consistency and ACL checks | **65/65 pass** (`scripts/validate.py`) |
| Provider core OSPF and VPNv4 session | **Tested on FRRouting**, not Cisco ([results](validation/frr-core-test/results.txt)) |
| MPLS LDP, label forwarding, VRF, end-to-end traffic | **Not tested** |
| Cisco IOS deployment in GNS3/EVE-NG | **Not yet done** |

See the [validation report](validation/validation-report.md).

## Objectives and business scenario
A fictional organisation needs private connectivity between its Head Office and two branches, central services at Head Office, and separation between staff, IT, cameras, servers and management. The provider must carry this without its core router knowing any customer route.

## Architecture
- **Customer:** CE-HO, CE-BR1, CE-BR2, CORE-SW1 (L3), ACCESS-SW1/2/3 (L2)
- **Provider (AS 65000):** PE1, P1, PE2
- **Endpoints:** SERVER1, PC-HO-IT, PC-HO-USER, CCTV-HO, PC-BR1, BR1-SERVER, PC-BR2, BR2-SERVER

## Technology
802.1Q, Rapid PVST+, SVIs, extended ACLs, port security, SSH, OSPF area 0, LDP, MP-BGP VPNv4, VRF, RD/RT, eBGP (PE-CE), DHCP relay, DNS.

## Design summary
| Area | Decision |
|---|---|
| VLANs | 10 Management, 20 IT, 30 Users, 40 CCTV, 50 Servers, 999 unused native |
| Addressing | Site = third octet: HO `.10-.50`, BR1 `.1xx`, BR2 `.2xx`. Provider uses 10.0.0.0/8 |
| OSPF | Process 100, area 0, point-to-point core links, passive by default |
| MPLS | LDP with Loopback0 router IDs, core links only |
| VPN | VRF `ENTERPRISE-CUSTOMER`, RT 65000:100, RD 65000:101 (PE1) and 65000:201 (PE2) |
| PE-CE | eBGP with a unique AS per site, inbound and outbound prefix filters |
| Security | Inbound ACLs, VTY restrictions, SSH only, port security, unused ports shut |

Details: [design](docs/design.md) · [addressing](docs/addressing.md)

## Repository layout
```
configs/       router, switch and server configurations
diagrams/      Mermaid, draw.io, SVG, PNG
docs/          design, addressing, implementation, commands, verification, troubleshooting, interview
scripts/       validate.py, diagram.py
validation/    report, static results, FRR core test
screenshots/   evidence checklist
```

## Build the lab
1. Follow the [GNS3 / EVE-NG guide](docs/implementation-guide.md).
2. Replace `<ENABLE-SECRET>` and `<ADMIN-SECRET>` before pasting configs. Do not commit real secrets.
3. Work through [verification](docs/verification.md).

```bash
python3 scripts/validate.py
```

## Key verification commands
```
show ip ospf neighbor
show mpls ldp neighbor
show mpls forwarding-table
show bgp vpnv4 unicast all summary
show ip route vrf ENTERPRISE-CUSTOMER
```

## Troubleshooting
Twelve scenarios in [docs/troubleshooting.md](docs/troubleshooting.md), for example: LDP down, VPNv4 routes missing, wrong route target, VLAN missing from a trunk, ACL blocking valid traffic.

## Screenshots
None yet. Only captures from a real running lab will be added; see the [checklist](screenshots/README.md).

## Limitations
- Single P router and single links: no redundancy.
- One customer VRF, so isolation between two customers is designed for but not demonstrated.
- ACLs are stateless; a firewall would be used in production.
- No internet access, QoS, AAA or CoPP configuration.

## Future improvements
Second VRF with overlapping addresses · redundant P/PE with BFD · dual-homed CE · TACACS+ · CoPP · QoS · Ansible deployment and checks.

## Learning outcomes
Designing L3VPN end to end, separating underlay from overlay, controlling routes with RT and prefix filters, writing stateless ACLs that allow return traffic, and fault-finding layer by layer.
