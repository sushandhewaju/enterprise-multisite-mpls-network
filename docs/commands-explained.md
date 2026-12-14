# Configuration commands explained

## All devices
| Command | Purpose |
|---|---|
| `service password-encryption` | Obscures plain passwords (weak, type 7) |
| `enable secret` / `username ... secret` | Hashed privileged and login passwords |
| `ip domain name` + `crypto key generate rsa` | Needed to enable SSH |
| `ip ssh version 2`, `transport input ssh` | SSHv2 only, no Telnet |
| `access-class MGMT-ACCESS in` | Limits who can open a VTY session |
| `exec-timeout 10 0` | Closes idle sessions after 10 minutes |
| `logging buffered`, `logging host`, `ntp server` | Local and central logs with correct time |

## Switching
| Command | Purpose |
|---|---|
| `vlan 30` / `name USERS` | Creates and names a VLAN |
| `spanning-tree mode rapid-pvst` | Fast convergence, one instance per VLAN |
| `spanning-tree vlan ... root primary` | Makes CORE-SW1 the root |
| `switchport mode access` / `access vlan` | Untagged host port in one VLAN |
| `switchport trunk encapsulation dot1q` / `mode trunk` | 802.1Q tagged link |
| `switchport trunk native vlan 999` | Moves untagged traffic to an unused VLAN |
| `switchport trunk allowed vlan` | Carries only the listed VLANs |
| `switchport nonegotiate` | Disables DTP |
| `port-security maximum / sticky / violation restrict` | Limits MACs; drops and counts violations |
| `spanning-tree portfast` + `bpduguard enable` | Quick host ports; err-disable if a switch appears |
| `interface range` + `shutdown` | Disables unused ports |
| `interface Vlan10`, `ip default-gateway` | L2 switch management address |

## Layer 3 switch and branch routing
| Command | Purpose |
|---|---|
| `ip routing` | Enables routing between SVIs |
| `interface Vlan30` + `ip address` | VLAN gateway |
| `ip helper-address` | Relays DHCP to SERVER1 |
| `ip access-group X in` | Filters traffic entering the interface |
| `no switchport` | Makes a switch port a routed port |
| `ip route 0.0.0.0 0.0.0.0` | Default route towards CE-HO |
| `encapsulation dot1Q 30` | Router subinterface for a VLAN |

## Provider
| Command | Purpose |
|---|---|
| `ip cef` | Required for MPLS forwarding |
| `mpls label protocol ldp`, `mpls ip` | Enables LDP on an interface |
| `mpls ldp router-id Loopback0 force` | Stable LDP ID, applied immediately |
| `router ospf 100`, `passive-interface default` | No hellos except where re-enabled |
| `ip ospf network point-to-point` | No DR election |
| `vrf definition`, `rd`, `route-target` | Customer table and VPN membership |
| `vrf forwarding` | Puts an interface in the VRF (removes its IP, so apply first) |
| `no bgp default ipv4-unicast` | Address families must be activated deliberately |
| `update-source Loopback0` | Session sourced from the loopback |
| `send-community extended` | Sends route targets |
| `prefix-list ... in`, `maximum-prefix 50 80` | Accept only expected routes; warn at 80% |
