# Troubleshooting scenarios

These are designed fault scenarios, not incidents from a live deployment. To practise, introduce the fault in the lab and work it through.

## 1. OSPF neighbours not forming
**Symptoms:** No FULL state on PE or P

**Possible causes:** Shutdown link, area or timer mismatch, passive interface, MTU mismatch, wrong subnet

**Diagnostics:** `show ip ospf neighbor`, `show ip ospf interface`, `show ip interface brief`, `debug ip ospf adj`

**Resolution:** Check link up/up; ping the far /31 address; confirm area 0 and `no passive-interface`; match MTU and timers.

**Verify:** Neighbour is FULL.

## 2. LDP neighbour not establishing
**Symptoms:** OSPF is FULL but no LDP peer

**Possible causes:** `mpls ip` missing, router-ID loopback not in OSPF, TCP/UDP 646 filtered, password mismatch

**Diagnostics:** `show mpls interfaces`, `show mpls ldp discovery`, `show mpls ldp neighbor`

**Resolution:** Add `mpls ip` on both ends; ping peer loopback from Loopback0; advertise the loopback; remove the filter.

**Verify:** State Oper.

## 3. PE loopbacks unreachable
**Symptoms:** Ping PE1 to PE2 loopback fails

**Possible causes:** Loopback not in OSPF, one adjacency down, static route overriding

**Diagnostics:** `show ip route 10.255.0.3`, `traceroute 10.255.0.3 source Loopback0`

**Resolution:** Find the last hop that replies; fix that router's adjacency or OSPF on Loopback0.

**Verify:** `ping 10.255.0.3 source Loopback0` succeeds.

## 4. MP-BGP session down
**Symptoms:** VPNv4 summary shows Idle or Active

**Possible causes:** Loopback unreachable, missing update-source, wrong AS or neighbour address

**Diagnostics:** `show bgp vpnv4 unicast all summary`, `show ip bgp neighbors 10.255.0.3`

**Resolution:** Test loopback reachability; correct remote-as; add `update-source Loopback0`; activate under vpnv4.

**Verify:** PfxRcd shows a number.

## 5. VPNv4 routes not appearing
**Symptoms:** Session up, zero prefixes

**Possible causes:** CE session down, neighbour not activated, extended communities not sent, prefix filter too strict

**Diagnostics:** `show ip bgp vpnv4 vrf ENTERPRISE-CUSTOMER summary`, `show bgp vpnv4 unicast all`, `show ip prefix-list`

**Resolution:** Confirm PE learns CE routes; check `send-community extended`; compare filter with CE networks; `clear ip bgp * soft`.

**Verify:** Routes listed under the remote RD.

## 6. VRF route import failing
**Symptoms:** Route in VPNv4 table but not in VRF

**Possible causes:** Import RT does not match remote export RT

**Diagnostics:** `show vrf detail ENTERPRISE-CUSTOMER`, `show bgp vpnv4 unicast all 192.168.130.0`

**Resolution:** Read the route's RT; set `route-target import 65000:100`.

**Verify:** Route appears in the VRF table.

## 7. Branch cannot reach Head Office
**Symptoms:** PC ping fails

**Possible causes:** Gateway, trunk, eBGP, VPN route, return route, CE-HO static route, ACL

**Diagnostics:** `traceroute from PC`, `show ip route on CE-BR1`, `show ip route vrf on PE2 and PE1`, `show access-lists`

**Resolution:** Test gateway, then CE to 192.168.50.1, then check routes in both directions.

**Verify:** Ping 192.168.50.10 succeeds.

## 8. VLAN cannot reach another VLAN
**Symptoms:** Gateway replies, remote VLAN does not

**Possible causes:** `ip routing` missing, SVI down, wrong host gateway, ACL

**Diagnostics:** `show ip route`, `show ip interface brief`, `show access-lists`

**Resolution:** Enable ip routing; ensure the VLAN exists with an active port; check ACL policy intends to allow it.

**Verify:** Allowed pairs ping.

## 9. Trunk not carrying a VLAN
**Symptoms:** Hosts in one VLAN lose their gateway

**Possible causes:** VLAN missing from allowed list or VLAN database, native VLAN mismatch

**Diagnostics:** `show interfaces trunk`, `show vlan brief`

**Resolution:** `switchport trunk allowed vlan add <id>` on both ends (omitting `add` replaces the list).

**Verify:** VLAN shows as forwarding.

## 10. ACL blocking legitimate traffic
**Symptoms:** One service fails while ping works

**Possible causes:** Missing permit, wrong order, return traffic not permitted

**Diagnostics:** `show access-lists`, `show ip interface Vlan30`

**Resolution:** Find the deny hit in logs; insert a specific permit with a sequence number above the deny.

**Verify:** Service works, other denies remain.

## 11. Client gets no DHCP address
**Symptoms:** 169.254.x.x or no lease

**Possible causes:** Helper address missing, dnsmasq down, no scope for giaddr, ACL blocks bootps

**Diagnostics:** `debug ip dhcp server packet`, `on SERVER1 journalctl -u dnsmasq`, `show ip interface Vlan30`

**Resolution:** Check relay; confirm SERVER1 reachable from the gateway address; check the scope.

**Verify:** Client leases from .100-.200.

## 12. Port err-disabled or dropping
**Symptoms:** Host link down or silent

**Possible causes:** BPDU guard triggered or port-security violation

**Diagnostics:** `show interfaces status err-disabled`, `show port-security interface Gi0/1`

**Resolution:** Remove the switch or extra device; `clear port-security sticky`; `shutdown` then `no shutdown`.

**Verify:** Port connected, violations stop.
