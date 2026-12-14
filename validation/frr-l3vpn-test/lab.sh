#!/bin/bash
# Runs inside the test VM. FRRouting on Linux namespaces, NOT Cisco IOS.
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
NODES="pe1 p1 pe2 ceho br1 br2 core hopc pc1 pc2"
for n in $NODES; do ip netns add $n; ip -n $n link set lo up
  ip netns exec $n sh -c 'echo 1 > /proc/sys/net/ipv4/ip_forward; echo 0 > /proc/sys/net/ipv4/conf/all/rp_filter'; done
# link nodeA ifA ipA nodeB ifB ipB
link(){ ip link add $2 netns $1 type veth peer name $5 netns $4; ip -n $1 addr add $3 dev $2; ip -n $4 addr add $6 dev $5; ip -n $1 link set $2 up; ip -n $4 link set $5 up; }
link pe1 core0 10.0.0.0/31 p1 to-pe1 10.0.0.1/31
link p1 to-pe2 10.0.0.2/31 pe2 core0 10.0.0.3/31
link pe1 ce-ho 10.1.0.0/31 ceho wan 10.1.0.1/31
link pe2 ce-br1 10.1.0.2/31 br1 wan 10.1.0.3/31
link pe2 ce-br2 10.1.0.4/31 br2 wan 10.1.0.5/31
link ceho lan 192.168.254.0/31 core uplink 192.168.254.1/31
link core v30 192.168.30.1/24 hopc eth0 192.168.30.100/24
link br1 v30 192.168.130.1/24 pc1 eth0 192.168.130.100/24
link br2 v30 192.168.230.1/24 pc2 eth0 192.168.230.100/24
ip -n hopc route add default via 192.168.30.1
ip -n pc1 route add default via 192.168.130.1
ip -n pc2 route add default via 192.168.230.1
ip -n core route add default via 192.168.254.0
ip -n ceho route add 192.168.30.0/24 via 192.168.254.1
i=1; for n in pe1 p1 pe2; do ip -n $n addr add 10.255.0.$i/32 dev lo; i=$((i+1)); done
for n in pe1 p1 pe2; do ip netns exec $n sh -c 'echo 100000 > /proc/sys/net/mpls/platform_labels'; done
for p in "pe1 core0" "p1 to-pe1" "p1 to-pe2" "pe2 core0"; do set -- $p; ip netns exec $1 sh -c "echo 1 > /proc/sys/net/mpls/conf/$2/input"; done
vrf(){ n=$1; shift; ip -n $n link add ENT type vrf table 100; ip -n $n link set ENT up
  for i in "$@"; do ip -n $n link set $i master ENT; done; }
vrf pe1 ce-ho
vrf pe2 ce-br1 ce-br2
echo "--- address check"; for n in pe1 pe2 ceho core; do echo "[$n]"; ip -n $n -br -4 addr; ip -n $n route; done

core_conf(){ id=$1; shift
  printf 'interface lo\n ip ospf area 0\n'
  for i in "$@"; do printf 'interface %s\n ip ospf area 0\n ip ospf network point-to-point\n' $i; done
  printf 'router ospf\n ospf router-id %s\n' $id
  :; }
pe_conf(){ id=$1; peer=$2; rd=$3; shift 3
  printf 'router bgp 65000\n bgp router-id %s\n no bgp default ipv4-unicast\n neighbor %s remote-as 65000\n neighbor %s update-source lo\n address-family ipv4 vpn\n  neighbor %s activate\n exit-address-family\n' $id $peer $peer $peer
  printf 'router bgp 65000 vrf ENT\n bgp router-id %s\n no bgp ebgp-requires-policy\n' $id
  for c in "$@"; do printf ' neighbor %s remote-as %s\n' ${c%:*} ${c#*:}; done
  printf ' address-family ipv4 unicast\n  redistribute connected\n  label vpn export auto\n  rd vpn export %s\n  rt vpn both 65000:100\n  export vpn\n  import vpn\n exit-address-family\n' $rd; }
ce_conf(){ asn=$1; peer=$2; shift 2
  printf 'router bgp %s\n no bgp ebgp-requires-policy\n neighbor %s remote-as 65000\n address-family ipv4 unicast\n' $asn $peer
  for net in "$@"; do printf '  network %s\n' $net; done; printf ' exit-address-family\n'; }

start(){ n=$1; shift; mkdir -p /etc/frr/$n /var/run/frr/$n; touch /etc/frr/$n/vtysh.conf; chown -R frr:frr /etc/frr/$n /var/run/frr/$n
  for d in mgmtd zebra "$@"; do [ -x /usr/lib/frr/$d ] && ip netns exec $n /usr/lib/frr/$d -d -N $n --log file:/var/run/frr/$n/$d.log; sleep 1; done
  ip netns exec $n vtysh -N $n -f /tmp/$n.conf 2>&1 | grep -v vtysh.conf; }
{ core_conf 10.255.0.1 core0; pe_conf 10.255.0.1 10.255.0.3 65000:101 10.1.0.1:65101; } > /tmp/pe1.conf
core_conf 10.255.0.2 to-pe1 to-pe2 > /tmp/p1.conf
{ core_conf 10.255.0.3 core0; pe_conf 10.255.0.3 10.255.0.1 65000:201 10.1.0.3:65102 10.1.0.5:65103; } > /tmp/pe2.conf
ce_conf 65101 10.1.0.0 192.168.30.0/24 > /tmp/ceho.conf
ce_conf 65102 10.1.0.2 192.168.130.0/24 > /tmp/br1.conf
ce_conf 65103 10.1.0.4 192.168.230.0/24 > /tmp/br2.conf
start pe1 ospfd ldpd bgpd; start p1 ospfd ldpd; start pe2 ospfd ldpd bgpd
# LDP is entered command by command: vtysh -f rejects its address-family block
ldp(){ n=$1; id=$2; shift 2; a=(-c "configure terminal" -c "mpls ldp" -c "router-id $id" -c "address-family ipv4" -c "discovery transport-address $id")
  for i in "$@"; do a+=(-c "interface $i" -c "exit"); done; ip netns exec $n vtysh -N $n "${a[@]}"; }
ldp pe1 10.255.0.1 core0; ldp p1 10.255.0.2 to-pe1 to-pe2; ldp pe2 10.255.0.3 core0
start ceho bgpd; start br1 bgpd; start br2 bgpd
sleep 100

show(){ echo; echo "### $1# $2"; ip netns exec $1 vtysh -N $1 -c "$2" 2>&1 | grep -v vtysh.conf; }
run(){ n=$1; shift; echo; echo "### $n# $*"; ip netns exec $n "$@" 2>&1; }
echo "=====RESULTS====="
run p1 /usr/bin/bash -c 'for f in /proc/[0-9]*/comm; do cat $f; done | grep -c ldpd'
tail -n 8 /var/run/frr/p1/ldpd.log
show p1 "show ip ospf neighbor"
show p1 "show mpls ldp neighbor"
show p1 "show mpls table"
show pe1 "show mpls ldp binding"
show pe1 "show bgp ipv4 vpn summary"
show pe1 "show bgp ipv4 vpn"
show pe1 "show ip route vrf ENT"
show pe2 "show ip route vrf ENT"
show ceho "show ip route bgp"
run hopc ping -c 4 192.168.130.100
run hopc ping -c 4 192.168.230.100
run pc1 ping -c 4 192.168.30.100
run pc1 ping -c 4 192.168.230.100
echo; echo "### labelled packets captured on P1 during HO -> Branch 1 ping"
ip netns exec p1 tcpdump -Z root -n -i to-pe1 -c 4 mpls > /tmp/a.txt 2>/dev/null & A=$!
ip netns exec p1 tcpdump -Z root -n -i to-pe2 -c 4 mpls > /tmp/b.txt 2>/dev/null & B=$!
sleep 5; ip netns exec hopc ping -c 4 192.168.130.100 >/dev/null; sleep 5; kill $A $B 2>/dev/null; wait $A $B
echo "-- PE1 side of P1"; cat /tmp/a.txt; echo "-- PE2 side of P1"; cat /tmp/b.txt
echo; echo "### fault test: remove route-target import on PE1"
ip netns exec pe1 vtysh -N pe1 -c "conf t" -c "router bgp 65000 vrf ENT" -c "address-family ipv4 unicast" -c "rt vpn import 65000:999" >/dev/null 2>&1; sleep 15
run hopc ping -c 2 -W 2 192.168.130.100
show pe1 "show ip route vrf ENT 192.168.130.0/24"
echo; echo "### fix applied"
ip netns exec pe1 vtysh -N pe1 -c "conf t" -c "router bgp 65000 vrf ENT" -c "address-family ipv4 unicast" -c "rt vpn import 65000:100" >/dev/null 2>&1; sleep 20
run hopc ping -c 4 192.168.130.100
echo "=====END====="
