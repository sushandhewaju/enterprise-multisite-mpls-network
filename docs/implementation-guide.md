# GNS3 / EVE-NG implementation

## Images
You need legally licensed images, for example from a Cisco Modeling Labs subscription. None are included. The CML free tier's node limit is too small for this full topology.

| Platform | Use | Notes |
|---|---|---|
| IOSv (15.x) | All six routers | Recommended. Supports VRF, LDP, VPNv4; confirm on your release |
| IOSvL2 | CORE-SW1, ACCESS-SW1-3 | SVIs and trunks; port-security and some STP behaviour can differ from hardware |
| CSR1000v (IOS XE) | Router alternative | Interfaces are Gi1, Gi2...; MPLS may need a licence boot level; more RAM |
| Classic IOS in Dynamips | Router alternative | Feature set varies by image; check `show mpls ldp ?` and `vrf definition` |

Check a router image first: `mpls ip`, `vrf definition X`, and `address-family vpnv4` must all be accepted. Interface names in these configs assume IOSv/IOSvL2.

## Resources (approximate)
6 × IOSv at 512 MB, 4 × IOSvL2 at 768 MB, one small Linux VM for SERVER1 (512 MB), VPCS for other hosts. About 7 GB for nodes; use a 16 GB host with nested virtualisation.

## Cabling
| A | Port | B | Port |
|---|---|---|---|
| PE1 | Gi0/0 | P1 | Gi0/0 |
| P1 | Gi0/1 | PE2 | Gi0/0 |
| PE1 | Gi0/1 | CE-HO | Gi0/0 |
| PE2 | Gi0/1 | CE-BR1 | Gi0/0 |
| PE2 | Gi0/2 | CE-BR2 | Gi0/0 |
| CE-HO | Gi0/1 | CORE-SW1 | Gi0/0 |
| CORE-SW1 | Gi0/1 | ACCESS-SW1 | Gi0/0 |
| CORE-SW1 | Gi0/2 | SERVER1 | eth0 |
| ACCESS-SW1 | Gi0/1, 0/2, 0/3 | PC-HO-IT, PC-HO-USER, CCTV-HO | eth0 |
| CE-BR1 | Gi0/1 | ACCESS-SW2 | Gi0/0 |
| ACCESS-SW2 | Gi0/1, 0/2 | PC-BR1, BR1-SERVER | eth0 |
| CE-BR2 | Gi0/1 | ACCESS-SW3 | Gi0/0 |
| ACCESS-SW3 | Gi0/1, 0/2 | PC-BR2, BR2-SERVER | eth0 |

## Set up
**GNS3:** install the GNS3 VM, add the appliances under *File > Import appliance*, create a project, place and cable the nodes.
**EVE-NG:** copy your images into the correct `/opt/unetlab/addons/qemu/` folders, run `/opt/unetlab/wrappers/unl_wrapper -a fixpermissions`, create the lab and cable it.

## Load configurations
1. Boot a node and answer `no` to the setup dialog.
2. Replace the secret placeholders in a private copy.
3. `enable`, `configure terminal`, paste the file.
4. `crypto key generate rsa modulus 2048`
5. `copy running-config startup-config`

## SERVER1 and hosts
SERVER1: static 192.168.50.10/24, gateway 192.168.50.1; `apt install dnsmasq`, copy `configs/server/dnsmasq.conf` to `/etc/dnsmasq.d/lab.conf`, restart.
Branch servers: `ip 192.168.150.10/24 192.168.150.1` and `ip 192.168.250.10/24 192.168.250.1` (VPCS). Other VPCS: `ip dhcp`.
CCTV-HO is simulated by VPCS.

## Startup and test order
1. PE1, P1, PE2: OSPF, then LDP, then VPNv4.
2. CE routers: eBGP and VRF routes.
3. Switches: VLANs, trunks, spanning tree.
4. SERVER1, then DHCP clients.
5. End-to-end and ACL tests from [verification.md](verification.md).
