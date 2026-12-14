# Design

## Why L3VPN
The provider routes between customer sites while keeping each customer in its own VRF. P1 only switches labels, so it needs no customer routes.

## Underlay: OSPF
A link-state IGP gives fast convergence and a full view of the core. It carries only core links and loopbacks. LDP builds labels for those routes, and BGP next hops are PE loopbacks, so OSPF must work first.

- **Neighbours:** hellos must agree on area, timers, subnet, authentication and MTU; states go Init, 2-Way, ExStart, Exchange, Loading, Full. Point-to-point links skip DR/BDR election.
- **Router ID:** set explicitly to Loopback0. Without that, IOS picks the highest loopback, then the highest active interface address.
- **LSAs:** in this single area each router floods a Type 1 Router LSA. There are no Type 2 LSAs on point-to-point links.
- **Route installation:** each router runs SPF over the database and installs the best routes (AD 110).
- **Interface-based config** (`ip ospf 100 area 0`) is used instead of network statements, so what is enabled is visible on the interface.

## MPLS
MPLS forwards on a short label instead of a destination IP lookup.

| Term | Meaning here |
|---|---|
| LER (PE1, PE2) | Adds and removes labels at the edge |
| LSR (P1) | Swaps or pops labels in the core |
| FEC | Packets treated alike, such as all traffic towards 10.255.0.3/32 |
| LDP | Advertises label-to-prefix bindings (hello UDP 646, session TCP 646) |
| Control plane | OSPF, LDP, BGP build the tables (RIB, LIB) |
| Data plane | CEF and the LFIB forward packets |

A customer packet crosses the core with two labels: an outer **transport** label (from LDP) to reach the far PE, and an inner **VPN** label (from MP-BGP) that tells that PE which VRF route to use. P1 is the penultimate hop, so it normally pops the transport label (implicit null).

## VRF, RD, RT
- **VRF:** a separate routing and forwarding table per customer.
- **RD:** prepended to an IPv4 prefix to make a unique VPNv4 route. This is why two customers could both use 192.168.10.0/24. It does not control membership.
- **RT:** a BGP extended community. Export tags routes; import decides which VRF accepts them.

## MP-BGP
Standard BGP carries IPv4 unicast. Multiprotocol BGP adds other address families; VPNv4 carries RD + prefix, the VPN label and route targets. PE1 and PE2 peer directly over loopbacks (iBGP, AS 65000).

Path of a route: CE-BR1 → eBGP → PE2 VRF → export (add RD, RT, label) → VPNv4 → PE1 → import on matching RT → PE1 VRF → eBGP → CE-HO.

## CE-PE routing: eBGP
| | eBGP (chosen) | OSPF |
|---|---|---|
| Policy | Prefix filters and max-prefix per neighbour | Harder to filter |
| Redistribution | None needed on the PE (same protocol) | OSPF to BGP and back |
| Familiarity | Needs ASNs and BGP knowledge | Simple for enterprise teams |
| Extras | Unique AS per site avoids `as-override` | Needs care with domain ID, DN bit |

CEs advertise with explicit `network` statements. CE-HO has static routes to its VLANs via CORE-SW1 so those statements match. The only redistribution is `redistribute connected` in the PE VRF, for the PE-CE links.

## Security and traffic policy
| Source | Allowed | Blocked |
|---|---|---|
| IT (V20) | Everything, including SSH to customer devices | - |
| HO Users (V30) | DHCP, DNS/HTTPS/SMB/ping to SERVER1, branch users and servers | Management, IT (replies only), CCTV |
| CCTV (V40) | DHCP, SERVER1, replies to IT | Everything else |
| Branch users/servers at HO | SERVER1, HO users, HO servers | HO Management, IT, CCTV (replies allowed) |
| Branch users | Normal access | All management subnets |

ACLs are stateless, so `established` and `echo-reply` lines permit return traffic. `established` only checks TCP flags; it is not a firewall. UDP services from IT to users or cameras (for example SNMP) would need extra entries.

Provider router management is limited to provider addresses. Customer device SSH is limited to the HO IT subnet.

**Further hardening (not configured):** CoPP, OSPF authentication, LDP and BGP passwords, TTL security, TACACS+, DHCP snooping, Dynamic ARP Inspection, SNMPv3. CORE-SW1 and routers send syslog to SERVER1 (customer side), which needs an rsyslog service added; monitor neighbour changes and ACL denies.

## Enterprise services
SERVER1 runs DHCP and DNS (`configs/server/dnsmasq.conf`); NTP and syslog need their own services there. Relay with `ip helper-address` on HO SVIs and branch subinterfaces.

Branch DHCP path: PC broadcast → ACCESS-SW2 → CE-BR1 (relay sets giaddr 192.168.130.1) → PE2 → P1 → PE1 → CE-HO → CORE-SW1 → SERVER1. The server picks the scope from giaddr and replies to it. Trade-off: branches lose new leases if the WAN is down.
