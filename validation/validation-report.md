# Validation report (14 December 2026)

## Automatically validated
`python3 scripts/validate.py`: 65/65 passed ([output](static-results.txt)). Covers unique addresses and subnets, link pairs, router IDs, OSPF and MPLS placement, BGP peers, route targets, CE filters, trunk and gateway consistency, and 12 ACL flows in a simplified first-match model.
`dnsmasq --test`: syntax OK. draw.io file parses as XML.

## Tested in emulation (FRRouting, not Cisco)
[frr-core-test](frr-core-test/results.txt), three Linux network namespaces using the provider IP plan:
- OSPF adjacencies FULL and loopback routes installed
- PE1 to PE2 loopback ping, 4/4
- MP-BGP VPNv4 session established (0 prefixes, as no VRFs exist in this test)

The test uses its own FRR configuration, so it checks the design, not the IOS files.

## Manually reviewed
IOS syntax, ACL order, design documents and diagram.

## Not tested
No Cisco images or MPLS/VRF kernel support were available: IOS acceptance of the configs, LDP, label forwarding, VRF route exchange, eBGP PE-CE, switching, DHCP relay, SSH, port security and end-to-end traffic.
