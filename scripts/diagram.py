#!/usr/bin/env python3
"""Generates the Graphviz (SVG/PNG) and draw.io diagrams from one node/link list."""
import pathlib, subprocess, html
D = pathlib.Path(__file__).resolve().parent.parent / "diagrams"
# id: (label, x, y, kind, group)
N = {"PE1":("PE1\nLo0 10.255.0.1\nVRF ENTERPRISE-CUSTOMER\nRD 65000:101",250,60,"r","SP"),
 "P1":("P1\nLo0 10.255.0.2\nLDP/OSPF only, no VRF",620,60,"r","SP"),
 "PE2":("PE2\nLo0 10.255.0.3\nVRF ENTERPRISE-CUSTOMER\nRD 65000:201",990,60,"r","SP"),
 "CE-HO":("CE-HO\nAS 65101\nLo0 10.255.1.1",250,280,"r","HO"),
 "CORE-SW1":("CORE-SW1 (L3)\nV10 .10.1  V20 .20.1\nV30 .30.1  V40 .40.1\nV50 .50.1 (192.168.x.x)",250,430,"s","HO"),
 "ACCESS-SW1":("ACCESS-SW1 (L2)\nMgmt 192.168.10.2",250,590,"s","HO"),
 "SERVER1":("SERVER1\nVLAN 50 192.168.50.10\nDHCP / DNS",20,590,"h","HO"),
 "PC-HO-IT":("PC-HO-IT\nVLAN 20 DHCP",40,740,"h","HO"),
 "PC-HO-USER":("PC-HO-USER\nVLAN 30 DHCP",250,740,"h","HO"),
 "CCTV-HO":("CCTV-HO\nVLAN 40 DHCP",460,740,"h","HO"),
 "CE-BR1":("CE-BR1\nAS 65102\nV10 192.168.110.1\nV30 192.168.130.1\nV50 192.168.150.1",800,280,"r","B1"),
 "ACCESS-SW2":("ACCESS-SW2\nMgmt 192.168.110.2",800,450,"s","B1"),
 "PC-BR1":("PC-BR1\nVLAN 30 DHCP",700,600,"h","B1"),
 "BR1-SERVER":("BR1-SERVER\nVLAN 50\n192.168.150.10",890,600,"h","B1"),
 "CE-BR2":("CE-BR2\nAS 65103\nV10 192.168.210.1\nV30 192.168.230.1\nV50 192.168.250.1",1200,280,"r","B2"),
 "ACCESS-SW3":("ACCESS-SW3\nMgmt 192.168.210.2",1200,450,"s","B2"),
 "PC-BR2":("PC-BR2\nVLAN 30 DHCP",1100,600,"h","B2"),
 "BR2-SERVER":("BR2-SERVER\nVLAN 50\n192.168.250.10",1290,600,"h","B2")}
L = [("PE1","P1","Gi0/0 .0 - Gi0/0 .1\n10.0.0.0/31 OSPF 0 + MPLS"),("P1","PE2","Gi0/1 .2 - Gi0/0 .3\n10.0.0.2/31 OSPF 0 + MPLS"),
 ("PE1","CE-HO","Gi0/1 .0 - Gi0/0 .1\n10.1.0.0/31 eBGP"),("PE2","CE-BR1","Gi0/1 .2 - Gi0/0 .3\n10.1.0.2/31 eBGP"),("PE2","CE-BR2","Gi0/2 .4 - Gi0/0 .5\n10.1.0.4/31 eBGP"),
 ("CE-HO","CORE-SW1","Gi0/1 .0 - Gi0/0 .1\n192.168.254.0/31"),("CORE-SW1","ACCESS-SW1","Gi0/1 - Gi0/0\nTrunk 10,20,30,40"),("CORE-SW1","SERVER1","Gi0/2 VLAN 50"),
 ("ACCESS-SW1","PC-HO-IT","Gi0/1"),("ACCESS-SW1","PC-HO-USER","Gi0/2"),("ACCESS-SW1","CCTV-HO","Gi0/3"),
 ("CE-BR1","ACCESS-SW2","Gi0/1 - Gi0/0\nTrunk 10,30,50"),("ACCESS-SW2","PC-BR1","Gi0/1"),("ACCESS-SW2","BR1-SERVER","Gi0/2"),
 ("CE-BR2","ACCESS-SW3","Gi0/1 - Gi0/0\nTrunk 10,30,50"),("ACCESS-SW3","PC-BR2","Gi0/1"),("ACCESS-SW3","BR2-SERVER","Gi0/2")]
G = {"SP":("MPLS Service Provider (AS 65000)","#fff4e5"),"HO":("Head Office","#eaf2ff"),"B1":("Branch Office 1","#ecf8ee"),"B2":("Branch Office 2","#f5eefc")}
FILL = {"r":"#1f4e79","s":"#2e7d5b","h":"#ffffff"}
q = lambda s: '"' + s.replace('\n','\\n') + '"'
dot = ['graph net { rankdir=TB; splines=true; nodesep=0.45; ranksep=0.9; bgcolor=white; fontname="DejaVu Sans";',
       'node [shape=box, style="rounded,filled", fontname="DejaVu Sans", fontsize=11]; edge [fontname="DejaVu Sans", fontsize=9, color="#555555"];']
for g,(title,col) in G.items():
    dot.append(f'subgraph cluster_{g} {{ label={q(title)}; style="rounded,filled"; color="{col}";')
    for i,(lab,x,y,k,gr) in N.items():
        if gr==g: dot.append(f'{q(i)} [label={q(lab)}, fillcolor="{FILL[k]}", fontcolor="{"#111111" if k=="h" else "#ffffff"}"];')
    if g=="SP": dot.append('{rank=same; "PE1"; "P1"; "PE2";}')
    dot.append('}')
for a,b,l in L: dot.append(f'{q(a)} -- {q(b)} [label={q(l)}];')
dot.append('}')
(D/"topology.dot").write_text("\n".join(dot))
for f in ("svg","png"): subprocess.run(["dot",f"-T{f}","-Gdpi=110",str(D/"topology.dot"),"-o",str(D/f"topology.{f}")],check=True)
c = ['<mxfile><diagram name="MPLS L3VPN"><mxGraphModel grid="1" gridSize="10"><root><mxCell id="0"/><mxCell id="1" parent="0"/>']
for g,(x,y,w,h) in {"SP":(200,10,980,170),"HO":(0,240,640,590),"B1":(680,240,390,450),"B2":(1090,240,390,450)}.items():
    c.append(f'<mxCell id="g{g}" value="{G[g][0]}" style="rounded=1;arcSize=3;verticalAlign=top;fontStyle=1;fillColor={G[g][1]};strokeColor=#999999;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
br = lambda s: html.escape(s).replace("\n","&#10;")
for i,(lab,x,y,k,g) in N.items():
    c.append(f'<mxCell id="{i}" value="{br(lab)}" style="rounded=1;whiteSpace=wrap;fontSize=11;fillColor={FILL[k]};fontColor={"#111111" if k=="h" else "#ffffff"};" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="170" height="90" as="geometry"/></mxCell>')
for n,(a,b,l) in enumerate(L):
    c.append(f'<mxCell id="e{n}" value="{br(l)}" style="endArrow=none;fontSize=9;labelBackgroundColor=#ffffff;" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
(D/"topology.drawio").write_text("".join(c)+"</root></mxGraphModel></diagram></mxfile>\n")
m = ["flowchart TB"]
for g,(title,_) in G.items():
    m.append(f'  subgraph {g}["{title}"]')
    if g=="SP": m.append("    direction LR")
    for i,(lab,x,y,k,gr) in N.items():
        if gr==g: m.append(f'    {i}["{lab.replace(chr(10),"<br/>")}"]')
    m.append("  end")
for a,b,l in L: m.append(f'  {a} ---|"{l.replace(chr(10),"<br/>")}"| {b}')
(D/"topology.mmd").write_text("\n".join(m)+"\n")
