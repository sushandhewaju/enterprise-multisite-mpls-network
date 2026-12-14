# Lab evidence (real output, FRRouting)

Captured on 14 December 2026 from [frr-l3vpn-test](../validation/frr-l3vpn-test/): FRRouting on an Ubuntu kernel with MPLS and VRF, in a QEMU VM. **This is not Cisco IOS.** Syntax and label allocation differ. Full output: [results.txt](../validation/frr-l3vpn-test/results.txt).

## OSPF adjacencies
P1 is FULL with both PEs.

```
p1# show ip ospf neighbor
Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL
10.255.0.1        1 Full/-          2m06s             33.092s 10.0.0.0        to-pe1:10.0.0.1                      0     0     0
10.255.0.3        1 Full/-          1m59s             39.084s 10.0.0.3        to-pe2:10.0.0.2                      0     0     0
```

## LDP neighbours
Both sessions OPERATIONAL.

```
p1# show mpls ldp neighbor
AF   ID              State       Remote Address    Uptime
ipv4 10.255.0.1      OPERATIONAL 10.255.0.1      00:01:55
ipv4 10.255.0.3      OPERATIONAL 10.255.0.3      00:01:49
```

## Label forwarding
P1 pops the transport label towards each PE (implicit null).

```
p1# show mpls table
Inbound Label  Type  Nexthop   Outbound Label  
 -----------------------------------------------
 16             LDP   10.0.0.0  implicit-null   
 17             LDP   10.0.0.3  implicit-null
```

## VPNv4 session
Four prefixes received from PE2.

```
pe1# show bgp ipv4 vpn summary
BGP router identifier 10.255.0.1, local AS number 65000 vrf-id 0
BGP table version 0
RIB entries 3, using 576 bytes of memory
Peers 1, using 724 KiB of memory

Neighbor        V         AS   MsgRcvd   MsgSent   TblVer  InQ OutQ  Up/Down State/PfxRcd   PfxSnt Desc
10.255.0.3      4      65000         9         8        0    0    0 00:01:51            4        2 N/A

Total number of neighbors 1
```

## VRF routes on PE1
`label 17/80` = transport label 17, VPN label 80.

```
pe1# show ip route vrf ENT
VRF ENT:
C>* 10.1.0.0/31 is directly connected, ce-ho, 00:02:27
B>  10.1.0.2/31 [20/0] via 10.255.0.3 (vrf default) (recursive), label 80, weight 1, 00:01:50
  *                      via 10.0.0.1, core0 (vrf default), label 17/80, weight 1, 00:01:50
B>  10.1.0.4/31 [20/0] via 10.255.0.3 (vrf default) (recursive), label 80, weight 1, 00:01:50
  *                      via 10.0.0.1, core0 (vrf default), label 17/80, weight 1, 00:01:50
B>* 192.168.30.0/24 [20/0] via 10.1.0.1, ce-ho, weight 1, 00:01:52
B>  192.168.130.0/24 [20/0] via 10.255.0.3 (vrf default) (recursive), label 80, weight 1, 00:01:47
  *                           via 10.0.0.1, core0 (vrf default), label 17/80, weight 1, 00:01:47
B>  192.168.230.0/24 [20/0] via 10.255.0.3 (vrf default) (recursive), label 80, weight 1, 00:01:42
  *                           via 10.0.0.1, core0 (vrf default), label 17/80, weight 1, 00:01:42
```

## Head Office to Branch 1


```
hopc# ping -c 4 192.168.130.100
PING 192.168.130.100 (192.168.130.100) 56(84) bytes of data.
64 bytes from 192.168.130.100: icmp_seq=1 ttl=59 time=4.29 ms
64 bytes from 192.168.130.100: icmp_seq=2 ttl=59 time=1.86 ms
64 bytes from 192.168.130.100: icmp_seq=3 ttl=59 time=0.938 ms
64 bytes from 192.168.130.100: icmp_seq=4 ttl=59 time=1.09 ms

--- 192.168.130.100 ping statistics ---
4 packets transmitted, 4 received, 0% packet loss, time 3007ms
rtt min/avg/max/mdev = 0.938/2.043/4.291/1.343 ms
```

## Labels on the wire
Two labels on the PE1 side, one after P1 pops the outer label.

```
### labelled packets captured on P1 during HO -> Branch 1 ping
-- PE1 side of P1
12:58:50.555689 MPLS (label 17, tc 0, ttl 61) (label 80, tc 0, [S], ttl 61) IP 192.168.30.100 > 192.168.130.100: ICMP echo request, id 465, seq 1, length 64
12:58:50.556814 MPLS (label 80, tc 0, [S], ttl 62) IP 192.168.130.100 > 192.168.30.100: ICMP echo reply, id 465, seq 1, length 64
12:58:51.558623 MPLS (label 17, tc 0, ttl 61) (label 80, tc 0, [S], ttl 61) IP 192.168.30.100 > 192.168.130.100: ICMP echo request, id 465, seq 2, length 64
12:58:51.558931 MPLS (label 80, tc 0, [S], ttl 62) IP 192.168.130.100 > 192.168.30.100: ICMP echo reply, id 465, seq 2, length 64
-- PE2 side of P1
12:58:50.556492 MPLS (label 80, tc 0, [S], ttl 61) IP 192.168.30.100 > 192.168.130.100: ICMP echo request, id 465, seq 1, length 64
12:58:50.556800 MPLS (label 16, tc 0, ttl 62) (label 80, tc 0, [S], ttl 62) IP 192.168.130.100 > 192.168.30.100: ICMP echo reply, id 465, seq 1, length 64
12:58:51.558701 MPLS (label 80, tc 0, [S], ttl 61) IP 192.168.30.100 > 192.168.130.100: ICMP echo request, id 465, seq 2, length 64
12:58:51.558920 MPLS (label 16, tc 0, ttl 62) (label 80, tc 0, [S], ttl 62) IP 192.168.130.100 > 192.168.30.100: ICMP echo reply, id 465, seq 2, length 64
```

## Fault and fix: route-target import
Import was changed to 65000:999 on PE1. Remote routes left the VRF and pings failed; restoring 65000:100 recovered.

```
### fault test: remove route-target import on PE1

### hopc# ping -c 2 -W 2 192.168.130.100
PING 192.168.130.100 (192.168.130.100) 56(84) bytes of data.
From 192.168.254.0 icmp_seq=1 Destination Net Unreachable
From 192.168.254.0 icmp_seq=2 Destination Net Unreachable

--- 192.168.130.100 ping statistics ---
2 packets transmitted, 0 received, +2 errors, 100% packet loss, time 1003ms


### pe1# show ip route vrf ENT 192.168.130.0/24
% Network not in table

### fix applied

### hopc# ping -c 4 192.168.130.100
PING 192.168.130.100 (192.168.130.100) 56(84) bytes of data.
64 bytes from 192.168.130.100: icmp_seq=1 ttl=59 time=1.05 ms
64 bytes from 192.168.130.100: icmp_seq=2 ttl=59 time=1.05 ms
64 bytes from 192.168.130.100: icmp_seq=3 ttl=59 time=0.973 ms
64 bytes from 192.168.130.100: icmp_seq=4 ttl=59 time=0.894 ms

--- 192.168.130.100 ping statistics ---
4 packets transmitted, 4 received, 0% packet loss, time 3007ms
rtt min/avg/max/mdev = 0.894/0.992/1.051/0.064 ms
```
