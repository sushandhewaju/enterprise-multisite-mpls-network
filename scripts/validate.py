#!/usr/bin/env python3
"""Static consistency checks of configs/. Proves internal consistency, NOT that IOS accepts them."""
import re, sys, glob, ipaddress as ip, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
cfg = {pathlib.Path(f).stem: open(f).read() for f in glob.glob(str(root / "configs/*/*.cfg"))}
results = []
def check(ok, name): results.append((bool(ok), name))
def interfaces(t):
    return {m[1]: m[2] for m in re.finditer(r"^interface (?!range)(\S+)\n((?: .*\n)*)", t, re.M)}
def addr(body):
    m = re.search(r"^ ip address (\S+) (\S+)", body, re.M)
    return ip.ip_interface(f"{m[1]}/{m[2]}") if m else None
I = {d: interfaces(t) for d, t in cfg.items()}
A = {(d, n): addr(b) for d, ifs in I.items() for n, b in ifs.items() if addr(b)}

check(len(cfg) == 10, "10 device configurations present")
ips = [a.ip for a in A.values()]
check(len(ips) == len(set(ips)), "all interface IP addresses are unique")
nets = sorted({a.network for a in A.values()}, key=str)
check(not [(x, y) for i, x in enumerate(nets) for y in nets[i+1:] if x.overlaps(y)], "no partially or fully overlapping subnets")

for a, b in [(("PE1","GigabitEthernet0/0"),("P1","GigabitEthernet0/0")), (("P1","GigabitEthernet0/1"),("PE2","GigabitEthernet0/0")),
             (("PE1","GigabitEthernet0/1"),("CE-HO","GigabitEthernet0/0")), (("PE2","GigabitEthernet0/1"),("CE-BR1","GigabitEthernet0/0")),
             (("PE2","GigabitEthernet0/2"),("CE-BR2","GigabitEthernet0/0")), (("CE-HO","GigabitEthernet0/1"),("CORE-SW1","GigabitEthernet0/0"))]:
    check(A[a].network == A[b].network and A[a].ip != A[b].ip, f"link {a[0]} <-> {b[0]} shares one /31")

rid = {}
for d in ("PE1","P1","PE2"):
    rid[d] = str(A[(d,"Loopback0")].ip)
    check(f"router-id {rid[d]}" in cfg[d], f"{d} OSPF router ID equals Loopback0")
    check("mpls ldp router-id Loopback0 force" in cfg[d], f"{d} LDP router ID is Loopback0")
    for n, b in I[d].items():
        core = bool(re.search(r"description TO_(P1|PE1|PE2)", b))
        check(("mpls ip" in b) == core, f"{d} {n}: MPLS enabled only if core facing")
        if core: check("ip ospf 100 area 0" in b and f"no passive-interface {n}" in cfg[d], f"{d} {n}: OSPF area 0, not passive")

for d, peer in (("PE1","PE2"), ("PE2","PE1")):
    t = cfg[d]
    check(f"neighbor {rid[peer]} remote-as 65000" in t and f"neighbor {rid[peer]} update-source Loopback0" in t, f"{d} iBGP to {peer} loopback, AS 65000")
    check(re.search(rf"address-family vpnv4\n  neighbor {rid[peer]} activate\n  neighbor {rid[peer]} send-community extended", t), f"{d} VPNv4 active with extended communities")
rt = lambda d, k: set(re.findall(rf"route-target {k} (\S+)", cfg[d]))
check(rt("PE1","export") == rt("PE2","import") and rt("PE2","export") == rt("PE1","import"), "route targets match both ways")
check(re.findall(r" rd (\S+)", cfg["PE1"]) != re.findall(r" rd (\S+)", cfg["PE2"]), "each PE has its own RD")

for ce, pe, pif, pl in [("CE-HO","PE1","GigabitEthernet0/1","FROM-CE-HO"), ("CE-BR1","PE2","GigabitEthernet0/1","FROM-CE-BR1"), ("CE-BR2","PE2","GigabitEthernet0/2","FROM-CE-BR2")]:
    asn = re.search(r"router bgp (\d+)", cfg[ce])[1]
    cip, pip = A[(ce,"GigabitEthernet0/0")].ip, A[(pe,pif)].ip
    check(f"neighbor {cip} remote-as {asn}" in cfg[pe] and f"neighbor {pip} remote-as 65000" in cfg[ce], f"{ce} <-> {pe} eBGP addresses and AS numbers match")
    check("vrf forwarding ENTERPRISE-CUSTOMER" in I[pe][pif], f"{pe} {pif} is in the customer VRF")
    adv = {str(ip.ip_network(f"{n}/{m}")) for n, m in re.findall(r"network (\S+) mask (\S+)", cfg[ce])}
    allowed = set(re.findall(rf"ip prefix-list {pl} seq \d+ permit (\S+)", cfg[pe]))
    check(adv == allowed, f"{ce} advertised prefixes equal the {pe} inbound filter")

def trunk(d, i): return set(re.search(r"allowed vlan (\S+)", I[d][i])[1].split(","))
def access(d): return {m for b in I[d].values() for m in re.findall(r"access vlan (\d+)", b) if m != "999"}
check(trunk("CORE-SW1","GigabitEthernet0/1") == trunk("ACCESS-SW1","GigabitEthernet0/0"), "HO trunk allowed lists match on both ends")
check(access("ACCESS-SW1") <= trunk("ACCESS-SW1","GigabitEthernet0/0"), "HO access VLANs are carried on the trunk")
for n in (1, 2):
    sw, ce = f"ACCESS-SW{n+1}", f"CE-BR{n}"
    sub = set(re.findall(r"encapsulation dot1Q (\d+)", cfg[ce]))
    check(trunk(sw,"GigabitEthernet0/0") == sub, f"{sw} trunk matches {ce} subinterfaces")
    check(access(sw) <= sub, f"{sw} access VLANs have a gateway")
    gw = re.search(r"ip default-gateway (\S+)", cfg[sw])[1]
    check(gw == str(A[(ce,"GigabitEthernet0/1.10")].ip), f"{sw} default gateway is valid")
check("ip route 0.0.0.0 0.0.0.0 " + str(A[("CE-HO","GigabitEthernet0/1")].ip) in cfg["CORE-SW1"], "core default route points to CE-HO")

# ACL evaluation: first match wins, implicit deny
def acl(d, name):
    return [l.split() for l in re.search(rf"^ip access-list extended {name}\n((?: .*\n)*)", cfg[d], re.M)[1].splitlines() if l.split()[0] in ("permit","deny")]
PORT = {"domain":53, "bootps":67, "bootpc":68}
def take(t):
    w = t.pop(0)
    net = ip.ip_network("0.0.0.0/0") if w == "any" else None
    if w == "host": net = ip.ip_network(t.pop(0) + "/32")
    elif w != "any": net = ip.ip_network(f"{w}/{t.pop(0)}")
    port = None
    if t and t[0] == "eq": t.pop(0); p = t.pop(0); port = PORT.get(p) or int(p)
    return net, port
def evaluate(rules, proto, s, d, dport=None, sport=None, est=False, icmp=None):
    for r in rules:
        t = [x for x in r if x != "log"]; action, p = t.pop(0), t.pop(0)
        sn, sp = take(t); dn, dp = take(t)
        if p != "ip" and p != proto: continue
        if ip.ip_address(s) not in sn or ip.ip_address(d) not in dn: continue
        if (sp and sp != sport) or (dp and dp != dport): continue
        if "established" in t and not est: continue
        if t and t[0] in ("echo","echo-reply","unreachable","time-exceeded") and t[0] != icmp: continue
        return action == "permit"
    return False
U,C,IT,S = "192.168.30.100","192.168.40.10","192.168.20.100","192.168.50.10"
flows = [("CORE-SW1","USERS-IN",True,"user DNS to SERVER1",dict(proto="udp",s=U,d=S,dport=53)),
 ("CORE-SW1","USERS-IN",True,"user ping to Branch 1 PC",dict(proto="icmp",s=U,d="192.168.130.100",icmp="echo")),
 ("CORE-SW1","USERS-IN",True,"user ping to Branch 2 PC",dict(proto="icmp",s=U,d="192.168.230.100",icmp="echo")),
 ("CORE-SW1","USERS-IN",False,"user SSH to management",dict(proto="tcp",s=U,d="192.168.10.2",dport=22)),
 ("CORE-SW1","USERS-IN",False,"user to IT workstation",dict(proto="tcp",s=U,d=IT,dport=445)),
 ("CORE-SW1","CCTV-IN",True,"camera to recorder",dict(proto="tcp",s=C,d=S,dport=554)),
 ("CORE-SW1","CCTV-IN",False,"camera opens session to IT",dict(proto="tcp",s=C,d=IT,dport=445)),
 ("CORE-SW1","CCTV-IN",True,"camera reply to IT session",dict(proto="tcp",s=C,d=IT,sport=443,est=True)),
 ("CORE-SW1","FROM-WAN-IN",False,"branch user to HO management",dict(proto="tcp",s="192.168.130.100",d="192.168.10.2",dport=22)),
 ("CORE-SW1","FROM-WAN-IN",True,"branch user to SERVER1",dict(proto="tcp",s="192.168.230.100",d=S,dport=443)),
 ("CE-BR1","BRANCH-USERS-IN",False,"Branch 1 user to HO management",dict(proto="tcp",s="192.168.130.100",d="192.168.10.1",dport=22)),
 ("CE-BR1","BRANCH-USERS-IN",True,"Branch 1 to Branch 2",dict(proto="icmp",s="192.168.130.100",d="192.168.230.100",icmp="echo"))]
for d, n, want, label, f in flows:
    check(evaluate(acl(d,n), **f) == want, f"ACL {n}: {label} is {'permitted' if want else 'denied'}")

for ok, n in results: print("PASS" if ok else "FAIL", n)
print(f"\n{sum(o for o,_ in results)}/{len(results)} checks passed")
sys.exit(0 if all(o for o,_ in results) else 1)
