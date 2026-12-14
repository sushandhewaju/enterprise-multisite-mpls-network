# Troubleshooting scenarios

These are designed fault scenarios, not incidents from a live deployment. To practise, introduce the fault in the lab and work it through.

## 1. OSPF neighbours not forming
**Symptoms:** No FULL state on PE or P

**Possible causes:** Shutdown link, area or timer mismatch, passive interface, MTU mismatch, wrong subnet

**Diagnostics:** `show ip ospf neighbor`, `show ip ospf interface`, `show ip interface brief`, `debug ip ospf adj`

**Resolution:**

1. Check link up/up.
2. Ping the far /31 address.
3. Confirm area 0 and `no passive-interface`.
4. Match MTU and timers.

**Verify:** Neighbour is FULL.

## 2. LDP neighbour not establishing
**Symptoms:** OSPF is FULL but no LDP peer

**Possible causes:** `mpls ip` missing, router-ID loopback not in OSPF, TCP/UDP 646 filtered, password mismatch

**Diagnostics:** `show mpls interfaces`, `show mpls ldp discovery`, `show mpls ldp neighbor`

**Resolution:**

1. Add `mpls ip` on both ends.
2. Ping peer loopback from Loopback0.
3. Advertise the loopback.
4. Remove the filter.

**Verify:** State Oper.

## 3. PE loopbacks unreachable
**Symptoms:** Ping PE1 to PE2 loopback fails

**Possible causes:** Loopback not in OSPF, one adjacency down, static route overriding

**Diagnostics:** `show ip route 10.255.0.3`, `traceroute 10.255.0.3 source Loopback0`

**Resolution:**

1. Find the last hop that replies.
2. Fix that router's adjacency or OSPF on Loopback0.

**Verify:** `ping 10.255.0.3 source Loopback0` succeeds.

## 4. MP-BGP session down
**Symptoms:** VPNv4 summary shows Idle or Active

**Possible causes:** Loopback unreachable, missing update-source, wrong AS or neighbour address

**Diagnostics:** `show bgp vpnv4 unicast all summary`, `show ip bgp neighbors 10.255.0.3`

**Resolution:**

1. Test loopback reachability.
2. Correct remote-as.
3. Add `update-source Loopback0`.
4. Activate under vpnv4.

**Verify:** PfxRcd shows a number.

## 5. VPNv4 routes not appearing
**Symptoms:** Session up, zero prefixes

**Possible causes:** CE session down, neighbour not activated, extended communities not sent, prefix filter too strict

**Diagnostics:** `show ip bgp vpnv4 vrf ENTERPRISE-CUSTOMER summary`, `show bgp vpnv4 unicast all`, `show ip prefix-list`

**Resolution:**

1. Confirm PE learns CE routes.
2. Check `send-community extended`.
3. Compare filter with CE networks.
4. `clear ip bgp * soft`.

**Verify:** Routes listed under the remote RD.

## 6. VRF route import failing
**Symptoms:** Route in VPNv4 table but not in VRF

**Possible causes:** Import RT does not match remote export RT

**Diagnostics:** `show vrf detail ENTERPRISE-CUSTOMER`, `show bgp vpnv4 unicast all 192.168.130.0`

**Resolution:**

1. Read the route's RT.
2. Set `route-target import 65000:100`.

**Verify:** Route appears in the VRF table.

## 7. Branch cannot reach Head Office
**Symptoms:** PC ping fails

**Possible causes:** Gateway, trunk, eBGP, VPN route, return route, CE-HO static route, ACL

**Diagnostics:** `traceroute from PC`, `show ip route on CE-BR1`, `show ip route vrf on PE2 and PE1`, `show access-lists`

**Resolution:**

1. Test gateway, then CE to 192.168.50.1, then check routes in both directions.

**Verify:** Ping 192.168.50.10 succeeds.

## 8. VLAN cannot reach another VLAN
**Symptoms:** Gateway replies, remote VLAN does not

**Possible causes:** `ip routing` missing, SVI down, wrong host gateway, ACL

**Diagnostics:** `show ip route`, `show ip interface brief`, `show access-lists`

**Resolution:**

1. Enable ip routing.
2. Ensure the VLAN exists with an active port.
3. Check ACL policy intends to allow it.

**Verify:** Allowed pairs ping.

## 9. Trunk not carrying a VLAN
**Symptoms:** Hosts in one VLAN lose their gateway

**Possible causes:** VLAN missing from allowed list or VLAN database, native VLAN mismatch

**Diagnostics:** `show interfaces trunk`, `show vlan brief`

**Resolution:**

1. `switchport trunk allowed vlan add <id>` on both ends (omitting `add` replaces the list).

**Verify:** VLAN shows as forwarding.

## 10. ACL blocking legitimate traffic
**Symptoms:** One service fails while ping works

**Possible causes:** Missing permit, wrong order, return traffic not permitted

**Diagnostics:** `show access-lists`, `show ip interface Vlan30`

**Resolution:**

1. Find the deny hit in logs.
2. Insert a specific permit with a sequence number above the deny.

**Verify:** Service works, other denies remain.

## 11. Client gets no DHCP address
**Symptoms:** 169.254.x.x or no lease

**Possible causes:** Helper address missing, dnsmasq down, no scope for giaddr, ACL blocks bootps

**Diagnostics:** `debug ip dhcp server packet`, `on SERVER1 journalctl -u dnsmasq`, `show ip interface Vlan30`

**Resolution:**

1. Check relay.
2. Confirm SERVER1 reachable from the gateway address.
3. Check the scope.

**Verify:** Client leases from .100-.200.

## 12. Port err-disabled or dropping
**Symptoms:** Host link down or silent

**Possible causes:** BPDU guard triggered or port-security violation

**Diagnostics:** `show interfaces status err-disabled`, `show port-security interface Gi0/1`

**Resolution:**

1. Remove the switch or extra device.
2. `clear port-security sticky`.
3. `shutdown` then `no shutdown`.

**Verify:** Port connected, violations stop.
