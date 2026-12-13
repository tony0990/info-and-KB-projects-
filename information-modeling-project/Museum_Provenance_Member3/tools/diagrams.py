"""One model definition -> Crow's Foot + Chen (SVG, PNG, .drawio) + Mermaid for Member 3's part."""
import os
from html import escape
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "diagrams")
NAVY, TEAL, LINE = "#1f3a5f", "#0f766e", "#475569"
HEAD, ROW = 32, 21
# name: x, y, w, attributes (first of a non-subtype = identifier), kind
ENT = {
 "OBJECT": (50,90,230,["object_id","accession_no","title"],"other"),
 "OWNERSHIP_PERIOD": (600,90,250,["period_id","start_from – start_to","end_from – end_to","is_ongoing","certainty"],"key"),
 "PARTY": (1500,90,260,["party_id","name","party_type"],"main"),
 "PERSON": (1320,420,180,["birth_year","death_year"],"sub"),
 "INSTITUTION": (1530,420,190,["institution_type"],"sub"),
 "CONSERVATOR": (1750,420,190,["specialty"],"sub"),
 "LOCATION": (50,510,230,["location_id","name","location_type"],"other"),
 "EVENT": (600,430,250,["event_id","event_type","year_from – year_to","notes"],"main"),
 "RESTORATION": (320,760,220,["treatment","condition_before","condition_after"],"sub"),
 "LOAN": (615,760,220,["insurance_value"],"other"),
 "ACQUISITION": (880,760,220,["method","price_amount","currency"],"sub"),
}
# num, a, b, verb, card_a, card_b, points (a -> b), total_a, total_b, diamond centre, rel attribute
REL = [
 ("6","OBJECT","OWNERSHIP_PERIOD","has","1","0N",[(280,135),(600,135)],False,True,(440,135),None),
 ("7","PARTY","OWNERSHIP_PERIOD","owns in","1","0N",[(1500,120),(850,120)],False,True,(1150,120),None),
 ("12","OBJECT","EVENT","undergoes","1","0N",[(165,185),(165,465),(600,465)],False,True,(340,465),None),
 ("13","EVENT","OWNERSHIP_PERIOD","starts","01","01",[(655,430),(655,235)],False,False,(655,332),None),
 ("14","EVENT","OWNERSHIP_PERIOD","ends","01","01",[(795,430),(795,235)],False,False,(795,332),None),
 ("20","EVENT","LOCATION","takes place at","0N","01",[(600,540),(280,540)],False,False,(440,540),None),
 ("15a","ACQUISITION","PARTY","transfers to","0N","1",[(1100,785),(1130,785),(1130,150),(1500,150)],True,False,(1130,345),None),
 ("15b","ACQUISITION","PARTY","transfers from","0N","01",[(1100,830),(1240,830),(1240,180),(1500,180)],False,False,(1240,620),None),
 ("18","CONSERVATOR","RESTORATION","carries out","0N","0N",[(1845,481),(1845,930),(430,930),(430,863)],False,False,(1500,930),"role"),
]
ISA = [("EVENT",(725,625),"d",True,["RESTORATION","LOAN","ACQUISITION"],690),
       ("PARTY",(1630,285),"o",False,["PERSON","INSTITUTION","CONSERVATOR"],360)]
W, H = 1980, 970
def box(n):
    x,y,w,a,_ = ENT[n]; return x,y,w,HEAD+ROW*len(a)+8
def fill(k): return {"key":TEAL,"other":"#64748b"}.get(k,NAVY)
def unit(p,q):
    dx,dy = q[0]-p[0], q[1]-p[1]; l = (dx*dx+dy*dy)**.5; return dx/l, dy/l
def cf_mark(p,d,card):
    px,py=p; dx,dy=d; nx,ny=-dy,dx; s=""
    def at(t,o=0): return px+dx*t+nx*o, py+dy*t+ny*o
    def ln(a,b): return f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{LINE}" stroke-width="2"/>'
    def circ(t): c=at(t); return f'<circle cx="{c[0]}" cy="{c[1]}" r="5.5" fill="#fff" stroke="{LINE}" stroke-width="2"/>'
    if card=="1": s+=ln(at(9,-9),at(9,9))+ln(at(17,-9),at(17,9))
    elif card=="01": s+=ln(at(10,-9),at(10,9))+circ(23)
    else: s+=ln(at(17),at(0,-10))+ln(at(17),at(0,10))+circ(24)
    return s
def text(x,y,t,size=14,color="#1e293b",anchor="middle",bold=False,extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" {extra}>{escape(t)}</text>'
def svg(chen):
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>']
    s.append(text(50,42,"Member 3 · owners, ownership periods and events · "+("Chen" if chen else "Crow’s Foot"),24,NAVY,"start",True))
    path=lambda pts,w=2,c=LINE: f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    for num,a,b,verb,ca,cb,pts,ta,tb,dc,attr in REL:
        s.append(path(pts))
        if chen:
            for tot,seg in ((ta,pts[:2]),(tb,pts[-2:][::-1])):
                if tot:  # double line = total participation
                    d=unit(*seg); n=(-d[1]*5,d[0]*5)
                    s.append(path([(p[0]+n[0],p[1]+n[1]) for p in seg]))
    for sup,(cx,cy),letter,total,subs,bus in ISA:
        x,y,w,h=box(sup); top=y+h
        if chen and total:
            s+=[path([(cx-4,top),(cx-4,cy)]),path([(cx+4,top),(cx+4,cy)])]
        else: s.append(path([(cx,top),(cx,cy)]))
        s.append(path([(cx,cy),(cx,bus)]))
        xs=[box(n)[0]+box(n)[2]/2 for n in subs]
        s.append(path([(min(xs),bus),(max(xs),bus)]))
        for n,xx in zip(subs,xs): s.append(path([(xx,bus),(xx,box(n)[1])]))
        s.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="#fff" stroke="{NAVY}" stroke-width="2"/>'+text(cx,cy+6,letter,17,NAVY,bold=True))
    for n,(x,y,w,attrs,k) in ENT.items():
        h=box(n)[3]
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="{fill(k)}" stroke-width="2"/><rect x="{x}" y="{y}" width="{w}" height="{HEAD}" fill="{fill(k)}"/>')
        s.append(text(x+w/2,y+22,n,15,"#fff",bold=True))
        for i,a in enumerate(attrs):
            s.append(text(x+10,y+HEAD+18+ROW*i,a,14,anchor="start",extra='text-decoration="underline"' if i==0 and k!="sub" and a.endswith("_id") else ""))
    for num,a,b,verb,ca,cb,pts,ta,tb,(mx,my),attr in REL:
        if chen:
            label=verb; hw=max(52,len(label)*5.2+18)
            s.append(f'<polygon points="{mx-hw},{my} {mx},{my-27} {mx+hw},{my} {mx},{my+27}" fill="#e6f4f1" stroke="{TEAL}" stroke-width="2"/>'+text(mx,my+5,label,13,bold=True))
            for card,seg in ((ca,pts[:2]),(cb,pts[-2:][::-1])):
                d=unit(*seg); lab="1" if card in("1","01") else ("N" if not (ca=="0N" and cb=="0N") else ("M" if seg[0]==pts[0] else "N"))
                s.append(text(seg[0][0]+d[0]*22-d[1]*13,seg[0][1]+d[1]*22+d[0]*13+5,lab,16,NAVY,bold=True))
            if attr:
                s.append(path([(mx,my-27),(mx,my-50)])+f'<ellipse cx="{mx}" cy="{my-66}" rx="36" ry="17" fill="#fff" stroke="{TEAL}" stroke-width="2"/>'+text(mx,my-61,attr,13))
        else:
            s.append(cf_mark(pts[0],unit(*pts[:2]),ca)+cf_mark(pts[-1],unit(pts[-1],pts[-2]),cb))
            lab=f"({num}) {verb}"+(f" [{attr}]" if attr else ""); w=len(lab)*7+10
            s.append(f'<rect x="{mx-w/2}" y="{my-12}" width="{w}" height="22" fill="#fff"/>'+text(mx,my+4,lab,13))
    s.append(text(50,H-12,"Grey = entity owned by another member, shown for context. d = disjoint, o = overlapping. No foreign keys (conceptual model). PERSON and INSTITUTION exclude each other; CONSERVATOR is a role that overlaps either. FAMILY is a party_type value.",13,"#64748b","start"))
    return "".join(s)+"</svg>"

# ---- draw.io (editable) ----
CF={"1":"ERmandOne","01":"ERzeroToOne","0N":"ERzeroToMany"}
def page(chen):
    c=['<mxCell id="0"/><mxCell id="1" parent="0"/>']; n=[0]
    def nid(): n[0]+=1; return f"c{n[0]}"
    def vertex(i,val,style,x,y,w,h,parent="1"):
        c.append(f'<mxCell id="{i}" value="{escape(val)}" style="{style}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    def edge(src,dst,style,val="",pts=()):
        a="".join(f'<mxPoint x="{x}" y="{y}"/>' for x,y in pts)
        c.append(f'<mxCell id="{nid()}" value="{escape(val)}" style="{style}" edge="1" parent="1" source="{src}" target="{dst}"><mxGeometry relative="1" as="geometry"><Array as="points">{a}</Array></mxGeometry></mxCell>')
    for name,(x,y,w,attrs,k) in ENT.items():
        h=box(name)[3]
        vertex(name,name,f"swimlane;startSize={HEAD};fillColor={fill(k)};fontColor=#ffffff;fontStyle=1;strokeColor={fill(k)};collapsible=0;",x,y,w,h)
        for i,a in enumerate(attrs):
            vertex(nid(),a,"text;align=left;spacingLeft=8;"+("fontStyle=4;" if i==0 and k!="sub" and a.endswith("_id") else ""),0,HEAD+ROW*i,w,ROW,name)
    frac=lambda name,p,pre: f"{pre}X={(p[0]-box(name)[0])/box(name)[2]:.4f};{pre}Y={(p[1]-box(name)[1])/box(name)[3]:.4f};{pre}Dx=0;{pre}Dy=0;"
    for num,a,b,verb,ca,cb,pts,ta,tb,(mx,my),attr in REL:
        if chen:
            d=f"d{num}"; vertex(d,verb,"rhombus;fillColor=#e6f4f1;strokeColor=#0f766e;fontStyle=1;",mx-70,my-27,140,54)
            for ent,card,tot in ((a,ca,ta),(b,cb,tb)):
                lab="1" if card in("1","01") else ("N" if not(ca==cb=="0N") else ("M" if ent==a else "N"))
                edge(ent,d,"endArrow=none;edgeStyle=orthogonalEdgeStyle;rounded=0;"+("shape=link;" if tot else ""),lab)
            if attr:
                vertex("attr",attr,"ellipse;",mx-36,my-85,72,34); edge("attr",d,"endArrow=none;")
        else:
            edge(a,b,f"edgeStyle=orthogonalEdgeStyle;rounded=0;startArrow={CF[ca]};endArrow={CF[cb]};startSize=14;endSize=14;startFill=0;endFill=0;"+frac(a,pts[0],"exit")+frac(b,pts[-1],"entry"),f"({num}) {verb}"+(f" [{attr}]" if attr else ""),pts[1:-1])
    for sup,(cx,cy),letter,total,subs,bus in ISA:
        i="isa"+sup; vertex(i,letter,"ellipse;fontStyle=1;fontSize=16;",cx-17,cy-17,34,34)
        edge(sup,i,"endArrow=none;"+("shape=link;" if chen and total else ""))
        for sb in subs:
            edge(i,sb,"edgeStyle=orthogonalEdgeStyle;rounded=0;endArrow=none;",pts=[(cx,bus),(box(sb)[0]+box(sb)[2]/2,bus)])
    return f'<diagram name="{"Chen" if chen else "Crows Foot"}"><mxGraphModel pageWidth="{W}" pageHeight="{H}"><root>{"".join(c)}</root></mxGraphModel></diagram>'

def timeline_svg():
    rows=[("Weber family",None,1925,"#2c4f7c","start unknown · ends 1915–1925"),("Ludwig Kaufmann",1935,1937,TEAL,"starts 1935 or 1937"),
      ("Becker",1937,1938,"#2c4f7c","1937–1938"),("German Reich",1938,1939,"#b45309","1938–1939"),
      ("Galerie Hartmann",1952,1960,"#64748b","1952–1960 · weak evidence"),("City Museum",1960,2026,NAVY,"1960 → ongoing")]
    X=lambda yr: 250+(yr-1900)*(1200/126)
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="520" viewBox="0 0 1500 520" font-family="Arial, sans-serif">']
    s.append(f'<rect x="{X(1939)}" y="30" width="{X(1945)-X(1939)}" height="420" fill="#fde2e2"/><rect x="{X(1933)}" y="30" width="{X(1945)-X(1933)}" height="420" fill="none" stroke="#b91c1c" stroke-dasharray="6 5"/>')
    s.append(text(X(1939),22,"Q1 window 1933–1945 · red = 6-year gap",16,"#b91c1c",bold=True))
    for i,(n,a,b,col,note) in enumerate(rows):
        y=45+i*68; s.append(text(232,y+25,n,18,NAVY,"end",True))
        if a is None:
            s.append(f'<rect x="{X(1900)}" y="{y}" width="{X(1915)-X(1900)}" height="36" fill="{col}" opacity=".35"/><rect x="{X(1915)}" y="{y}" width="{X(b)-X(1915)}" height="36" fill="{col}" opacity=".7"/>')
            left=X(b)
        else:
            s.append(f'<rect x="{X(a)}" y="{y}" width="{max(X(b)-X(a),6)}" height="36" fill="{col}" rx="3"/>'); left=X(b)
        if n=="City Museum": s.append(text(X(1993),y+23,note,15,"#fff",bold=True))
        else: s.append(text(left+10,y+24,note,15,"#334155","start"))
    s.append(f'<line x1="250" y1="460" x2="1450" y2="460" stroke="{LINE}" stroke-width="2"/>')
    for yr in (1900,1915,1925,1933,1945,1960,1975,1990,2005,2026):
        s.append(f'<line x1="{X(yr)}" y1="460" x2="{X(yr)}" y2="468" stroke="{LINE}" stroke-width="2"/>'+text(X(yr),488,str(yr),14))
    s.append(text(250,514,"TEST DATA: confirm every bar against Q4 run on the team database.",14,"#b91c1c","start",True))
    return "".join(s)+"</svg>"

def build():
    from playwright.sync_api import sync_playwright
    files={"member3_crowsfoot":(svg(False),W,H),"member3_chen":(svg(True),W,H),"vase_timeline":(timeline_svg(),1500,520)}
    with sync_playwright() as p:
        br=p.chromium.launch()
        for name,(body,w,h) in files.items():
            open(f"{OUT}/{name}.svg","w").write(body)
            pg=br.new_page(viewport={"width":w,"height":h},device_scale_factor=2)
            pg.set_content(f"<body style='margin:0'>{body}</body>"); pg.screenshot(path=f"{OUT}/{name}.png"); pg.close()
        br.close()
    open(f"{OUT}/member3_er.drawio","w").write("<mxfile>"+page(False)+page(True)+"</mxfile>")
    m={"1":"||","01":"|o","0N":"}o"}; mr={"1":"||","01":"o|","0N":"o{"}
    lines=["erDiagram"]+[f'    {a} {m[ca]}--{mr[cb]} {b} : "({n}) {v}"' for n,a,b,v,ca,cb,*_ in REL]
    for sup,_,_,total,subs,_ in ISA:
        lines+=[f'    {sup} ||--o| {s} : "is a ({"disjoint" if total else "overlapping"})"' for s in subs]
    open(f"{OUT}/member3_er.mmd","w").write("\n".join(lines)+"\n")
if __name__=="__main__": build()
