#!/bin/bash
# Control-plane test of the provider core on FRRouting (NOT Cisco IOS). Run as root on Linux.
# Covers: addressing, OSPF area 0, loopback reachability, PE1-PE2 VPNv4 session.
# No "set -e": vtysh reports LDP commands as unknown if the kernel lacks MPLS
for n in pe1 p1 pe2; do ip netns del $n 2>/dev/null || true; ip netns add $n; ip -n $n link set lo up; ip netns exec $n sh -c "echo 1 > /proc/sys/net/ipv4/ip_forward"; done
link(){ ip link add $2 netns $1 type veth peer name $5 netns $4; ip -n $1 addr add $3 dev $2; ip -n $4 addr add $6 dev $5; ip -n $1 link set $2 up; ip -n $4 link set $5 up; }
link pe1 eth0 10.0.0.0/31 p1 eth0 10.0.0.1/31
link p1 eth1 10.0.0.2/31 pe2 eth0 10.0.0.3/31
ip -n pe1 addr add 10.255.0.1/32 dev lo; ip -n p1 addr add 10.255.0.2/32 dev lo; ip -n pe2 addr add 10.255.0.3/32 dev lo

conf(){ # node router-id interfaces... 
  n=$1; id=$2; shift 2; f=/etc/frr/$n; mkdir -p $f /var/run/frr/$n; chown -R frr:frr $f /var/run/frr/$n
  { echo "hostname $n"
    echo "interface lo"; echo " ip ospf area 0"
    for i in "$@"; do echo "interface $i"; echo " ip ospf area 0"; echo " ip ospf network point-to-point"; done
    echo "router ospf"; echo " ospf router-id $id"
    if [ $n != p1 ]; then peer=10.255.0.3; [ $n = pe2 ] && peer=10.255.0.1
      printf 'router bgp 65000\n bgp router-id %s\n no bgp default ipv4-unicast\n neighbor %s remote-as 65000\n neighbor %s update-source lo\n address-family ipv4 vpn\n  neighbor %s activate\n exit-address-family\n' $id $peer $peer $peer
    fi; } > $f/frr.conf
  for d in mgmtd zebra ospfd bgpd; do [ -x /usr/lib/frr/$d ] && ip netns exec $n /usr/lib/frr/$d -d -N $n; sleep 1; done
  touch $f/vtysh.conf; ip netns exec $n vtysh -N $n -f $f/frr.conf
}
conf pe1 10.255.0.1 eth0
conf p1 10.255.0.2 eth0 eth1
conf pe2 10.255.0.3 eth0
sleep 60
for c in "pe1|show ip ospf neighbor" "p1|show ip ospf neighbor" "pe1|show ip route ospf" "pe1|show bgp ipv4 vpn summary"; do
  echo "### ${c%%|*}# ${c#*|}"; ip netns exec ${c%%|*} vtysh -N ${c%%|*} -c "${c#*|}"; done
echo "### pe1# ping PE2 loopback from PE1 loopback"; ip netns exec pe1 ping -c 4 -I 10.255.0.1 10.255.0.3
