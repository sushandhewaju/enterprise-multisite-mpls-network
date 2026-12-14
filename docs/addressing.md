# IP addressing

## VLANs and gateways
| VLAN | Name | Head Office | Branch 1 | Branch 2 |
|---|---|---|---|---|
| 10 | MANAGEMENT | 192.168.10.0/24 | 192.168.110.0/24 | 192.168.210.0/24 |
| 20 | IT | 192.168.20.0/24 | - | - |
| 30 | USERS | 192.168.30.0/24 | 192.168.130.0/24 | 192.168.230.0/24 |
| 40 | CCTV | 192.168.40.0/24 | - | - |
| 50 | SERVERS | 192.168.50.0/24 | 192.168.150.0/24 | 192.168.250.0/24 |

The gateway is `.1` in every subnet. Branch management VLAN 10 was added so branch switches are not managed from the user VLAN.

## Loopbacks
PE1 10.255.0.1 · P1 10.255.0.2 · PE2 10.255.0.3 · CE-HO 10.255.1.1 · CE-BR1 10.255.1.2 · CE-BR2 10.255.1.3 (all /32)

## Point-to-point links
| Link | Subnet |
|---|---|
| PE1-P1 | 10.0.0.0/31 |
| P1-PE2 | 10.0.0.2/31 |
| PE1-CE-HO | 10.1.0.0/31 |
| PE2-CE-BR1 | 10.1.0.2/31 |
| PE2-CE-BR2 | 10.1.0.4/31 |
| CE-HO-CORE-SW1 | 192.168.254.0/31 |

## Hosts
SERVER1 192.168.50.10 · BR1-SERVER 192.168.150.10 · BR2-SERVER 192.168.250.10. PCs and camera use DHCP, pool `.100-.200`.

## Subnetting decisions
/24 per VLAN is simple to read and leaves room to grow. /31 (RFC 3021) wastes no addresses on point-to-point links. /32 loopbacks give stable router IDs and BGP next hops. The third-octet pattern (10/110/210) identifies the site.

## Interface table
| Device | Interface | IP address | Mask | Description |
|---|---|---|---|---|
| ACCESS-SW2 | Vlan10 | 192.168.110.2 | 255.255.255.0 | SWITCH_MANAGEMENT |
| CE-BR1 | Loopback0 | 10.255.1.2 | 255.255.255.255 | Loopback |
| CE-BR1 | GigabitEthernet0/0 | 10.1.0.3 | 255.255.255.254 | WAN_TO_PE2 |
| CE-BR1 | GigabitEthernet0/1.10 | 192.168.110.1 | 255.255.255.0 | MANAGEMENT_GW |
| CE-BR1 | GigabitEthernet0/1.30 | 192.168.130.1 | 255.255.255.0 | USERS_GW |
| CE-BR1 | GigabitEthernet0/1.50 | 192.168.150.1 | 255.255.255.0 | SERVERS_GW |
| ACCESS-SW3 | Vlan10 | 192.168.210.2 | 255.255.255.0 | SWITCH_MANAGEMENT |
| CE-BR2 | Loopback0 | 10.255.1.3 | 255.255.255.255 | Loopback |
| CE-BR2 | GigabitEthernet0/0 | 10.1.0.5 | 255.255.255.254 | WAN_TO_PE2 |
| CE-BR2 | GigabitEthernet0/1.10 | 192.168.210.1 | 255.255.255.0 | MANAGEMENT_GW |
| CE-BR2 | GigabitEthernet0/1.30 | 192.168.230.1 | 255.255.255.0 | USERS_GW |
| CE-BR2 | GigabitEthernet0/1.50 | 192.168.250.1 | 255.255.255.0 | SERVERS_GW |
| ACCESS-SW1 | Vlan10 | 192.168.10.2 | 255.255.255.0 | SWITCH_MANAGEMENT |
| CE-HO | Loopback0 | 10.255.1.1 | 255.255.255.255 | Loopback |
| CE-HO | GigabitEthernet0/0 | 10.1.0.1 | 255.255.255.254 | WAN_TO_PE1 |
| CE-HO | GigabitEthernet0/1 | 192.168.254.0 | 255.255.255.254 | TO_CORE-SW1_Gi0/0 |
| CORE-SW1 | GigabitEthernet0/0 | 192.168.254.1 | 255.255.255.254 | ROUTED_LINK_TO_CE-HO_Gi0/1 |
| CORE-SW1 | Vlan10 | 192.168.10.1 | 255.255.255.0 | MANAGEMENT_GATEWAY |
| CORE-SW1 | Vlan20 | 192.168.20.1 | 255.255.255.0 | IT_GATEWAY |
| CORE-SW1 | Vlan30 | 192.168.30.1 | 255.255.255.0 | USERS_GATEWAY |
| CORE-SW1 | Vlan40 | 192.168.40.1 | 255.255.255.0 | CCTV_GATEWAY |
| CORE-SW1 | Vlan50 | 192.168.50.1 | 255.255.255.0 | SERVERS_GATEWAY |
| P1 | Loopback0 | 10.255.0.2 | 255.255.255.255 | ROUTER_ID_P1 |
| P1 | GigabitEthernet0/0 | 10.0.0.1 | 255.255.255.254 | TO_PE1_Gi0/0 |
| P1 | GigabitEthernet0/1 | 10.0.0.2 | 255.255.255.254 | TO_PE2_Gi0/0 |
| PE1 | Loopback0 | 10.255.0.1 | 255.255.255.255 | ROUTER_ID_PE1 |
| PE1 | GigabitEthernet0/0 | 10.0.0.0 | 255.255.255.254 | TO_P1_Gi0/0 |
| PE1 | GigabitEthernet0/1 | 10.1.0.0 | 255.255.255.254 | TO_CE-HO |
| PE2 | Loopback0 | 10.255.0.3 | 255.255.255.255 | ROUTER_ID_PE2 |
| PE2 | GigabitEthernet0/0 | 10.0.0.3 | 255.255.255.254 | TO_P1_Gi0/1 |
| PE2 | GigabitEthernet0/1 | 10.1.0.2 | 255.255.255.254 | TO_CE-BR1 |
| PE2 | GigabitEthernet0/2 | 10.1.0.4 | 255.255.255.254 | TO_CE-BR2 |
