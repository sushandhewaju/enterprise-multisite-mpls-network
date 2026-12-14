# Interview preparation

Build and break the lab yourself before presenting it as hands-on work. Until then, call it a design validated on FRRouting, not on Cisco.

## 30 technical questions

**1. What is an MPLS L3VPN?**
A provider service that routes between a customer's sites, keeping each customer in a VRF and carrying traffic across the core with labels.

**2. Difference between CE, PE and P?**
CE is the customer's edge. PE holds customer VRFs and pushes or pops labels. P only switches labels in the core.

**3. Why does P1 need no customer routes?**
It forwards on the transport label towards the egress PE loopback; the customer packet is hidden beneath.

**4. Why OSPF in the core?**
It converges quickly and provides loopback reachability, which LDP and iBGP depend on.

**5. Why loopbacks for router IDs and peering?**
They stay up while the router is up, independent of any one physical link.

**6. What does LDP do?**
Discovers neighbours and exchanges label bindings for IGP routes.

**7. Which ports does LDP use?**
UDP 646 for hellos and TCP 646 for the session.

**8. What is a FEC?**
A set of packets forwarded the same way, usually one IP prefix.

**9. What is penultimate hop popping?**
The router before the egress removes the transport label, saving the egress a lookup. It is signalled with implicit null.

**10. How many labels does VPN traffic carry here?**
Two on PE-to-P: transport and VPN. After P1 pops, only the VPN label remains.

**11. RD versus RT?**
RD makes a prefix unique. RT decides which VRFs import it.

**12. Why different RDs per PE?**
It keeps each PE's route distinct in VPNv4, which helps with multihoming and path diversity. RTs still match.

**13. How are overlapping addresses supported?**
Separate VRF tables locally and a unique RD+prefix in BGP.

**14. What is VPNv4?**
An MP-BGP address family carrying RD plus IPv4 prefix, with a label.

**15. Why send-community extended?**
Route targets are extended communities; without them the remote PE cannot import.

**16. Why no bgp default ipv4-unicast?**
So the PE peering carries only the address families explicitly activated.

**17. Why eBGP to the CE?**
Clear policy control, prefix limits and no redistribution on the PE.

**18. What if both branches used one ASN?**
Each would reject the other's routes through AS-path loop detection; as-override or allowas-in would be needed.

**19. Why prefix lists on the PE?**
So a customer mistake cannot inject unexpected routes.

**20. How does Branch 1 reach Branch 2?**
Both CEs are on PE2 in one VRF, so PE2 routes between them without crossing the core.

**21. Access versus trunk port?**
Access carries one untagged VLAN; trunk carries several with 802.1Q tags.

**22. Why change the native VLAN?**
To keep untagged traffic off a used VLAN and reduce double-tagging risk.

**23. What does PortFast with BPDU guard do?**
Brings host ports up quickly and disables them if a BPDU arrives.

**24. What is an SVI?**
A virtual Layer 3 interface for a VLAN, used as its gateway.

**25. What does ip helper-address do?**
Relays client broadcasts such as DHCP as unicast to a server and records the gateway in giaddr.

**26. Are these ACLs stateful?**
No. Return traffic needs its own permit; established only checks ACK or RST flags.

**27. Why apply ACLs inbound at the source gateway?**
Unwanted traffic is dropped early, before routing.

**28. Why SSH instead of Telnet?**
Telnet sends credentials in clear text.

**29. What protects the control plane?**
CoPP, routing authentication, filtering and TTL checks. These are recommendations here, not configured.

**30. What would you improve for production?**
Redundant paths and devices with BFD, firewalls, AAA, monitoring, QoS and tested change automation.

## 10 troubleshooting scenarios

**1. Branch 1 works but Branch 2 cannot reach Head Office.**
Common parts are fine. Check the PE2-CE-BR2 session, Gi0/2 VRF membership, FROM-CE-BR2 filter and BR2 ACL.

**2. All sites lose each other after a core change; OSPF is FULL.**
Check LDP and `mpls ip`; then the MP-BGP session and labels in CEF.

**3. Pings work, large transfers stall across the WAN.**
Suspect MTU: labels add 4 bytes each. Test with DF set and raise `mpls mtu` on core links where supported.

**4. OSPF stuck in EXSTART.**
Usually MTU mismatch. Compare `show ip ospf interface` and interface MTU.

**5. OSPF neighbour never appears on PE1.**
Check passive-interface, area and hellos on Gi0/0.

**6. LDP discovery sees the peer but no session.**
The transport address is unreachable; confirm the loopback is in OSPF.

**7. BGP is Active between PE1 and PE2.**
TCP 179 not completing: check loopback ping with source, and update-source on both sides.

**8. BGP session is up but PE1 lacks 192.168.230.0/24.**
Walk the path: CE-BR2 advertises it, PE2 accepts it, PE2 exports it, PE1 imports it.

**9. Head Office users lose DHCP after a trunk change.**
`allowed vlan 30` without `add` replaced the list. Restore 10,20,30,40.

**10. IT cannot SSH to a branch switch but ping works.**
Check the VTY ACL source, RSA keys, `transport input ssh` and the switch default gateway.

Scenarios 4-5 cover OSPF, 2 and 6 MPLS, 7-8 BGP, 9-10 VLAN and switching. Full steps: [troubleshooting.md](troubleshooting.md).

## Troubleshooting examples
**OSPF:** `show ip ospf neighbor` is empty on P1. `show ip ospf interface Gi0/0` shows it is passive. Fix: `router ospf 100`, `no passive-interface Gi0/0`. Verify FULL.

**MPLS:** OSPF is FULL but `show mpls ldp neighbor` lacks PE2. `show mpls interfaces` lacks Gi0/1 on P1. Fix: `mpls ip` on that interface. Verify state Oper.

**BGP/VPN:** VPNv4 is up but Branch 1 is missing from PE1's VRF. `show bgp vpnv4 unicast all 192.168.130.0` shows RT 65000:100; `show vrf detail` shows a different import. Fix: `route-target import 65000:100`. This fault was reproduced in the FRR lab ([evidence](lab-evidence.md)).

**VLAN:** HO users lose their gateway. `show interfaces trunk` omits VLAN 30. Fix: `switchport trunk allowed vlan add 30` on both ends. Verify with ping.

## Packet journey: HO user to Branch 1 PC
1. PC-HO-USER (192.168.30.x) sends to 192.168.130.x via its gateway after ARP.
2. ACCESS-SW1 tags the frame VLAN 30 on the trunk.
3. CORE-SW1 applies USERS-IN, then follows its default route to CE-HO.
4. CE-HO has a BGP route and forwards to PE1.
5. PE1 looks up the VRF, adds the VPN label, then the transport label towards 10.255.0.3.
6. P1 pops the transport label (penultimate hop).
7. PE2 uses the VPN label to pick the customer route and sends plain IP to CE-BR1.
8. CE-BR1 tags VLAN 30; ACCESS-SW2 delivers it.
9. The reply reverses the path; CORE-SW1's FROM-WAN-IN permits the echo reply.

The IP addresses do not change end to end; MAC addresses change at each routed hop and TTL decreases.

## How to present it
> "I designed a three-site network over an MPLS L3VPN. The provider runs OSPF and LDP, PE routers exchange customer routes with MP-BGP VPNv4 inside a VRF, and each site peers with eBGP. At Head Office I segmented five VLANs with ACLs. I wrote a script that checks addressing, peering, route targets and ACL behaviour, and ran the routed design on FRRouting with MPLS, where I could see the two-label stack in the core."

Only use the last sentence once you have run the test yourself and read the captures. After you run it on Cisco images, add what you verified and one fault you personally diagnosed.
