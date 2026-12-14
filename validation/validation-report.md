# Validation report (14 December 2026)

## Automatically validated
`python3 scripts/validate.py`: 65/65 passed ([output](static-results.txt)). Addresses, subnets, router IDs, OSPF and MPLS placement, BGP peers, route targets, CE filters, trunks, gateways and 12 ACL flows (simplified first-match model). `dnsmasq --test` passed.

## Tested in emulation (FRRouting, not Cisco)
[frr-l3vpn-test](frr-l3vpn-test/results.txt):
- OSPF FULL, LDP OPERATIONAL, penultimate hop popping
- MP-BGP VPNv4, VRF import/export, eBGP PE-CE for all three sites
- Pings between HO and both branches, and branch to branch
- Two-label stack captured on P1
- Route-target fault reproduced and fixed

The test has its own FRR configuration with one user subnet per site. It omits prefix filters, VLANs and ACLs, and checks the design rather than the IOS files.

[frr-core-test](frr-core-test/results.txt) is an earlier, lighter provider-only test.

## Manually reviewed
IOS syntax, ACL order, documents and diagrams. The Mermaid file was not render-checked (no headless browser); SVG and PNG were.

## Not tested
No Cisco images were available: IOS acceptance of the configs, VLANs, trunks, spanning tree, inter-VLAN routing, ACLs on a device, DHCP relay, DNS resolution by clients, SSH, port security.
