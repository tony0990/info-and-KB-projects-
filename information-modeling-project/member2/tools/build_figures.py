"""Draws Member 2's figures (SVG + PNG) and an editable draw.io file. Run: python tools/build_figures.py"""
import math
from pathlib import Path
from xml.sax.saxutils import escape
OUT = Path(__file__).resolve().parents[1] / "diagrams"
INK, LINE, HEAD, SOFT, GOLD, MUTED = "#1f2a44", "#44516b", "#22577a", "#f4f7fb", "#fff4dc", "#66728a"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"

def text(x, y, s, size=16, anchor="middle", color=INK, bold=False, under=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"'
            f'{" font-weight=\"700\"" if bold else ""}{" text-decoration=\"underline\"" if under else ""}>{escape(s)}</text>')
def path(pts, w=2, color=LINE):
    return f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="{color}" stroke-width="{w}"/>'
def rect(x, y, w, h, fill, stroke=HEAD, r=10, sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def save(name, w, h, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
           f'<rect width="{w}" height="{h}" fill="#ffffff"/>' + text(w/2, 52, title, 28, bold=True) + "".join(body) + "</svg>")
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    return name, w, h

# ---------- shared geometry ----------
BOX = {  # name: (x, y, w, h, attributes)
 "OBJECT": (60,190,270,150,["object_id","accession_no (optional)","title","object_type"]),
 "LOCATION": (1270,190,270,126,["location_id","name","location_type"]),
 "PARTY": (450,450,270,126,["party_id","name","party_type"]),
 "INSTITUTION": (860,450,270,78,["institution_type"]),
 "EVENT": (60,730,270,150,["event_id","event_type","year_from, year_to","notes"]),
 "LOAN": (600,730,270,126,["insurance_value"]),
 "EXHIBITION": (1270,730,270,150,["exhibition_id","title","start_date","end_date"]),
}
KEYS = {"object_id","location_id","party_id","event_id","exhibition_id"}
# (number, verb, points from A to B, symbol at A, symbol at B, label position)
RELS = [
 ("#8","is part of",[(105,190),(105,120),(285,120),(285,190)],"01","0N",(195,108)),
 ("#11","lies within",[(1315,190),(1315,120),(1495,120),(1495,190)],"01","0N",(1405,108)),
 ("#10","is kept at",[(330,225),(1270,225)],"0N","01",(650,213)),
 ("#9","is held by",[(330,300),(920,300),(920,450)],"0N","01",(625,288)),
 ("#21","is based at",[(1060,450),(1060,285),(1270,285)],"0N","01",(1160,273)),
 ("#22","organises",[(1130,500),(1200,500),(1200,770),(1270,770)],"01","0N",(1200,640)),
 ("#12","undergoes",[(195,340),(195,730)],"11","0N",(195,540)),
 ("#16a","is lent by",[(650,730),(650,576)],"0N","11",(650,655)),
 ("#16b","is borrowed by",[(820,730),(820,660),(920,660),(920,528)],"0N","11",(920,610)),
 ("#17","is shown at",[(870,825),(1270,825)],"0N","0N",(1070,813)),
 ("#19","is held at",[(1405,730),(1405,316)],"0N","11",(1405,540)),
]
ISA = [([(330,795),(600,795)], "subtype of EVENT"), ([(860,490),(720,490)], "subtype of PARTY")]  # parent -> child / child -> parent

def marker(end, nxt, kind):
    (x,y),(nx,ny) = end, nxt
    d = math.hypot(nx-x, ny-y); ux,uy = (nx-x)/d, (ny-y)/d; px,py = -uy,ux
    at = lambda a,b=0: (x+ux*a+px*b, y+uy*a+py*b)
    bar = lambda a: path([at(a,-10),at(a,10)], 2.4)
    circ = lambda a: f'<circle cx="{at(a)[0]}" cy="{at(a)[1]}" r="6.5" fill="#fff" stroke="{LINE}" stroke-width="2.2"/>'
    foot = path([at(0,-11),at(17),at(0,11)], 2.4)
    if kind=="11": return bar(10)+bar(18)
    if kind=="01": return bar(11)+circ(26)
    return foot+circ(25)

def entity(n, x,y,w,h, attrs):
    s = [rect(x,y,w,h,SOFT), f'<path d="M{x},{y+40} v-30 q0,-10 10,-10 h{w-20} q10,0 10,10 v30 z" fill="{HEAD}"/>', text(x+w/2,y+27,n,18,color="#fff",bold=True)]
    for i,a in enumerate(attrs):
        s.append(text(x+16, y+62+i*24, a, 15, "start", under=a in KEYS))
    return "".join(s)

def pill(x,y,s):
    w = len(s)*8+18
    return rect(x-w/2,y-16,w,23,"#fff","#fff",6,0)+text(x,y,s,14,color=MUTED)

def crowsfoot():
    b=[]
    for _,_,p,a,z,_ in RELS: b.append(path(p))
    for p,_ in ISA: b.append(path(p))
    for n,(x,y,w,h,at) in BOX.items(): b.append(entity(n,x,y,w,h,at))
    for num,verb,p,a,z,lab in RELS: b += [marker(p[0],p[1],a), marker(p[-1],p[-2],z), pill(*lab,f"{num} {verb}")]
    # inheritance triangles point at the supertype
    b.append(f'<path d="M330,795 l20,-12 v24 z" fill="#fff" stroke="{LINE}" stroke-width="2"/>')
    b.append(f'<path d="M720,490 l20,-12 v24 z" fill="#fff" stroke="{LINE}" stroke-width="2"/>')
    b += [pill(465,785,"is a (EVENT)"), pill(794,480,"is a")]
    # legend
    lx,ly=60,960
    for i,(k,label) in enumerate([("11","exactly one (must)"),("01","zero or one (may)"),("0N","zero or more (may)")]):
        x=lx+i*300; b += [path([(x,ly),(x+70,ly)]), marker((x+70,ly),(x,ly),k), text(x+85,ly+5,label,15,"start")]
    b.append(text(1540,965,"LOAN reaches its OBJECT through EVENT (#12)",15,"end",MUTED))
    return save("er_crowsfoot",1600,1000,"Member 2: objects, locations, loans and exhibitions (Crow’s Foot)",b)

# ---------- Chen ----------
def sh(p): return (p[0]*1.25+40, p[1]*1.25+40)
CHEN_POS = {"#8":(195,115),"#11":(1405,115),"#10":(650,225),"#9":(625,300),"#21":(1155,285),"#22":(1200,640),
            "#12":(195,540),"#16a":(650,655),"#16b":(920,610),"#17":(1070,825),"#19":(1405,540)}
CARD = {"11":("1",True),"01":("1",False),"0N":("N",False)}
TOTAL = {("#12",1),("#16a",0),("#16b",0),("#19",0)}  # (relationship, end) whose entity must take part
ATTR = {"OBJECT":[(35,390),(35,445),(290,385),(290,435)], "LOCATION":[(1205,395),(1310,420),(1505,395)],
        "PARTY":[(370,480),(370,525),(370,570)], "INSTITUTION":[(1060,590)], "EVENT":[(30,950),(170,950),(310,950),(450,935)],
        "LOAN":[(735,950)], "EXHIBITION":[(1120,950),(1265,950),(1400,950),(1530,950)]}
def chen():
    b=[]; ents={}
    for n,(x,y,w,h,at) in BOX.items():
        cx,cy=sh((x+w/2,y+h/2)); ents[n]=(cx,cy)
        for a,pos in zip(at,ATTR[n]):
            a = a.replace(" (optional)","")
            ax,ay=sh(pos); ax=min(max(ax,90),1940)
            rx=max(58,len(a)*4.3+12)
            b.append(path([(cx,cy),(ax,ay)],1.3,"#9aa5b8"))
            b.append(f'<ellipse cx="{ax}" cy="{ay}" rx="{rx}" ry="21" fill="#eef7f6" stroke="#2a7f7a" stroke-width="1.6"/>')
            b.append(text(ax,ay+5,a,14,under=a in KEYS))
    dia=[]
    for num,verb,p,a,z,_ in RELS:
        P=[sh(q) for q in p]
        for i,(kind,end,nxt) in enumerate([(a,P[0],P[1]),(z,P[-1],P[-2])]):
            label,_t=CARD[kind]
            total = (num,i) in TOTAL
            d=math.hypot(nxt[0]-end[0],nxt[1]-end[1]); ux,uy=(nxt[0]-end[0])/d,(nxt[1]-end[1])/d
            if total:
                seg=[(end[0]-uy*4,end[1]+ux*4),(end[0]-uy*4+ux*60,end[1]+ux*4+uy*60)]
                b.append(path(seg))
            lx,ly=end[0]+ux*46-uy*16,end[1]+uy*46+ux*16
            dia.append(text(lx,ly+6,label,19,color="#a14a00",bold=True))
        b.append(path(P))
        cx,cy=sh(CHEN_POS[num]); w=max(74,len(verb)*5.4+28)
        dia.append(f'<polygon points="{cx-w},{cy} {cx},{cy-40} {cx+w},{cy} {cx},{cy+40}" fill="{GOLD}" stroke="#a9781f" stroke-width="2"/>')
        dia += [text(cx,cy-3,verb,15,bold=True), text(cx,cy+16,num,13,color=MUTED)]
    for p,_ in ISA: b.append(path([sh(q) for q in p]))
    for n,(x,y,w,h,at) in BOX.items():
        cx,cy=ents[n]; X,Y=sh((x,y))
        b += [rect(X,Y,w*1.25,h*1.25,SOFT,HEAD,4,2.5), text(cx,cy+7,n,22,bold=True)]
    for q in [(410,795),(790,490)]:
        cx,cy=sh(q); dia += [f'<polygon points="{cx-30},{cy-20} {cx+30},{cy-20} {cx},{cy+24}" fill="#fff" stroke="{LINE}" stroke-width="2"/>', text(cx,cy-3,"ISA",13,bold=True)]
    b+=dia
    b.append(text(1000,1270,"Double line = total participation (must). Underline = identifier. Subtypes inherit the supertype’s identifier.",16,color=MUTED))
    return save("er_chen",2000,1290,"Member 2: objects, locations, loans and exhibitions (Chen)",b)

# ---------- worked examples ----------
def node(x,y,w,lines,fill=SOFT,stroke=HEAD,dash=False):
    h=24+22*len(lines)
    r=rect(x,y,w,h,fill,stroke)
    if dash: r=r.replace('stroke-width="2"','stroke-width="2" stroke-dasharray="7 5"')
    return r+"".join(text(x+w/2,y+28+i*22,l,16 if i==0 else 14,bold=i==0,color=INK if i==0 else MUTED) for i,l in enumerate(lines))
def statue():
    b=[path([(600,160),(600,200),(220,200),(220,250)]),path([(600,200),(600,250)]),path([(600,200),(980,200),(980,250)]),path([(600,320),(600,400)]),
       node(480,90,240,["Statue","root object"]),
       node(100,250,240,["Body","Institution A"],"#e3f1e6","#3c7d4f"), node(480,250,240,["Head","Institution B"],"#e6eefb","#3a5fa8"),
       node(860,250,240,["Arm","holder unknown (NULL)"],"#f2f2f2","#8b8b8b",True), node(480,400,240,["Eye (part of head)","Institution C"],"#fbeede","#a9781f"),
       rect(100,520,1000,56,GOLD,"#a9781f"), text(600,554,"Q2: 3 distinct known holders (A, B, C), so the statue is listed. NULL is not counted.",18,bold=True)]
    return save("statue_parts_q2",1200,610,"Q2 example: parts of parts held by different institutions",b)
def mask():
    b=[node(40,200,230,["Mask","held by University Museum"]), path([(270,230),(380,165)]), path([(270,230),(380,400)]),
       node(380,130,260,["Loan 1001 (touring)","family → university museum"],"#e6eefb","#3a5fa8"),
       node(380,365,260,["Loan 1002 (research)","no exhibition"],"#f2f2f2","#8b8b8b",True)]
    for i,(t,c) in enumerate([("Cairo Faces","Jan–Mar 2026"),("Alexandria Faces","Apr–May 2026"),("Luxor Faces","Jun–Jul 2026")]):
        y=90+i*100; b += [path([(640,165),(720,165),(720,y+35),(840,y+35)]), node(840,y,320,[t,c],"#e3f1e6","#3c7d4f")]
    b += [rect(100,500,1000,56,GOLD,"#a9781f"), text(600,534,"Q7: loan_count = 2, exhibition_count = 3. COUNT(DISTINCT …) counts loan 1001 once.",18,bold=True)]
    return save("mask_tour_q7",1200,590,"Q7 example: one touring loan, three exhibitions",b)

# ---------- editable draw.io ----------
def drawio():
    def cell(i,v,style,x,y,w,h): return f'<mxCell id="{i}" value="{escape(v,{chr(34):"&quot;"})}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
    def edge(i,v,s,t,style,pts=()):
        arr="".join(f'<mxPoint x="{x}" y="{y}"/>' for x,y in pts)
        return f'<mxCell id="{i}" value="{escape(v)}" style="{style}" edge="1" parent="1" source="{s}" target="{t}"><mxGeometry relative="1" as="geometry"><Array as="points">{arr}</Array></mxGeometry></mxCell>'
    def owner(pt):
        return next(n for n,(x,y,w,h,_) in BOX.items() if x<=pt[0]<=x+w and y<=pt[1]<=y+h)
    def anchor(pt,n,p):
        x,y,w,h,_=BOX[n]; return f"{p}X={(pt[0]-x)/w:.3f};{p}Y={(pt[1]-y)/h:.3f};{p}Dx=0;{p}Dy=0;"
    ER={"11":"ERmandOne","01":"ERzeroToOne","0N":"ERzeroToMany"}
    cf=[cell(n,"<b>"+n+"</b><hr>"+"<br>".join(f"<u>{a}</u>" if a in KEYS else a for a in at),"rounded=1;arcSize=6;whiteSpace=wrap;html=1;verticalAlign=top;fillColor=#f4f7fb;strokeColor=#22577a;",x,y,w,h) for n,(x,y,w,h,at) in BOX.items()]
    for num,verb,p,a,z,_ in RELS:
        s,t=owner(p[0]),owner(p[-1])
        cf.append(edge(num,f"{num} {verb}",s,t,f"html=1;edgeStyle=orthogonalEdgeStyle;startArrow={ER[a]};endArrow={ER[z]};startFill=0;endFill=0;startSize=14;endSize=14;"+anchor(p[0],s,"exit")+anchor(p[-1],t,"entry"),p[1:-1]))
    isa="html=1;endArrow=block;endFill=0;endSize=16;"
    cf += [edge("isa1","is a","LOAN","EVENT",isa), edge("isa2","is a","INSTITUTION","PARTY",isa)]
    ch=[]; 
    for n,(x,y,w,h,at) in BOX.items():
        cx,cy=sh((x+w/2,y+h/2)); ch.append(cell("c"+n,n,"whiteSpace=wrap;html=1;fontStyle=1;fillColor=#f4f7fb;strokeColor=#22577a;",*sh((x,y)),w*1.25,h*1.25))
        for i,(a,pos) in enumerate(zip(at,ATTR[n])):
            a=a.replace(" (optional)",""); ax,ay=sh(pos); ax=min(max(ax,90),1940); aid=f"a{n}{i}"
            ch += [cell(aid,f"<u>{a}</u>" if a in KEYS else a,"ellipse;whiteSpace=wrap;html=1;fillColor=#eef7f6;strokeColor=#2a7f7a;",ax-65,ay-21,130,42),
                   edge("e"+aid,"",aid,"c"+n,"endArrow=none;")]
    for num,verb,p,a,z,_ in RELS:
        cx,cy=sh(CHEN_POS[num]); d="d"+num
        ch.append(cell(d,f"{verb} {num}","rhombus;whiteSpace=wrap;html=1;fillColor=#fff4dc;strokeColor=#a9781f;",cx-80,cy-40,160,80))
        for i,(k,pt) in enumerate([(a,p[0]),(z,p[-1])]):
            st="endArrow=none;fontSize=16;fontStyle=1;"+("shape=link;" if (num,i) in TOTAL else "")
            off = f"exitX={0.25 if i==0 else 0.75};exitY=0;" if num in ("#8","#11") else ""
            ch.append(edge(f"{d}_{i}",CARD[k][0],"c"+owner(pt),d,st+off))
    for k,(s,t,q) in enumerate([("LOAN","EVENT",(410,795)),("INSTITUTION","PARTY",(790,490))]):
        cx,cy=sh(q); ch += [cell(f"i{k}","ISA","triangle;direction=south;whiteSpace=wrap;html=1;",cx-30,cy-22,60,46), edge(f"i{k}a","",f"c{s}",f"i{k}","endArrow=none;"), edge(f"i{k}b","",f"i{k}",f"c{t}","endArrow=none;")]
    page=lambda name,cells: f'<diagram name="{name}" id="{name[:4]}"><mxGraphModel grid="1" page="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram>'
    (OUT/"member2_er.drawio").write_text('<mxfile>'+page("Crows Foot",cf)+page("Chen",ch)+'</mxfile>',encoding="utf-8")

if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    figs=[crowsfoot(), chen(), statue(), mask()]; drawio()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br=p.chromium.launch(); pg=br.new_page(device_scale_factor=1.5)
        for name,w,h in figs:
            pg.set_viewport_size({"width":w,"height":h}); pg.goto((OUT/f"{name}.svg").as_uri()); pg.screenshot(path=str(OUT/f"{name}.png"))
        br.close()
