"""Builds documentation PDF, Word sections and slides. Run from anywhere: python tools/build.py"""
import os, re, json, base64
from html import escape as e
import content as C
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=f'{ROOT}/diagrams'
PG=f'{ROOT}/sql/postgresql'
def sql(n): return open(f'{PG}/{n}').read().strip()
R=json.load(open(f'{ROOT}/tests/results.json'))['results']
QS=[('Q1: definite gaps','04_q1_definite_gaps.sql'),('Q1P: possible gaps','05_q1p_possible_gaps.sql'),('Q4: full provenance','06_q4_provenance.sql'),
    ('Q6: confiscated objects','07_q6_confiscated.sql'),('Q8: repeated restorations','08_q8_restorations.sql'),
    ('Team query A: parts at different institutions','09_team_a_parts.sql'),('Team query B: contradictory claim pairs','10_team_b_claim_pairs.sql')]
SCOPE="Member 3 covers PARTY and its subtypes, OWNERSHIP_PERIOD, EVENT and its subtypes, relationships 6, 7, 12–15, 18 and 20, and queries Q1, Q4, Q6 and Q8 (tasks M3-01 to M3-07). Team queries A and B (the team's Q2 and Q3) are included only as integration checks; they belong to Members 2 and 4."
DATES=[("Confirmed (definite) gap","No period could cover these years, even at its widest possible dates. Reported by Q1."),
("Possible gap","No period certainly covers these years, but an uncertain one might. Reported by Q1P."),
("Unknown history","A bound is NULL. It is never treated as an exact year and never read as 'no owner'."),
("Certain core","start_to to end_from (to the present when ongoing). It is empty if either is unknown."),
("Gap before / after","Gaps touching 1933 or 1945 are labelled by gap_position: BEFORE_FIRST, INTERNAL, AFTER_LAST or NO_PERIODS."),
("Adopted gap rule","Team convention: gap_to − gap_from > 5. Recommendation for team discussion: switch to missing_years > 5, which lists only gaps of six or more uncovered calendar years.")]
INTEGRITY=[("Date order; ongoing has no end","CHECK","Both"),("Only acquisitions start or end a period, for the same object","Foreign keys","Both"),
("One start and one end period per event","UNIQUE","Both"),("An event cannot start and end the same period","CHECK","Both"),
("A subtype row matches event_type; no second subtype","Composite foreign key","Both"),("Every event has a subtype row","Deferred trigger","PostgreSQL; MariaDB: transaction + check C1"),
("PERSON and INSTITUTION match party_type","Composite foreign key","Both"),("A conservator is not a FAMILY","Check query C2","Application"),
("Overlapping periods","Allowed by design","—"),("A loan does not change the owner","No period can reference a loan","Both")]
NORM=[("1NF","Every column is atomic; several conservators are rows in restoration_conservator, not a list."),
("2NF","Composite keys: restoration_conservator(event_id, conservator_id) → role; period_evidence(period_id, claim_id) → stance. Each needs the whole key."),
("3NF (Member 3 tables)","party, person, institution, conservator, event and its subtypes, and ownership_period have no non-key attribute determining another. start_event_id is a unique (nullable) determinant; object_id beside it is kept consistent by a composite key. The fixed discriminator columns depend only on the key."),
("Issue outside Member 3","In claim, when claim_type = EVENT, event_id determines object_id: claim_id → event_id → object_id is transitive. Recommend Member 4 add FOREIGN KEY (event_id, object_id) → event to prevent disagreement, or derive object_id for event claims.")]
LIMITS=["Member 5's 01_schema.sql and Member 6's sample data were not available. All results come from an invented test fixture based on the shared logical model; integration with the real database is not verified.",
"Changes to confirm with Members 1 and 5: event_type in subtype tables, party_type in person and institution, and period event keys that reference acquisition.",
"certainty is one value per period and does not change gap logic: a DOUBTFUL period still counts as coverage.",
"Q1 and Q1P report whole objects only; parts are assumed to share the parent's history.",
"Q6 shows the holder of the whole object. Parts held elsewhere appear in team query A.",
"holder_id records current custody only and references institution, so a private person cannot be a holder.",
"Query B compares certain cores only; claims with a missing core bound are not paired."]
def testrows():
    return [(k,v['scen'],v['exp'],f"PG: {v['pg_m3'][0]} | MariaDB: {v['my_m3'][0]}",'Pass' if v['pg_m3'][1] and v['my_m3'][1] else 'FAIL') for k,v in R.items()]
METHOD="Executed on PostgreSQL 16 and MariaDB 10.11 against the test fixture (tests/run_tests.py). These are fixture results, not integration results. Gaps are written (from, to, difference, missing years). Ids ending in p test Q1P."
SCRIPT=[("Slide 1 · about 30 s","I own the people, the time and the events. An owner is a PARTY: a person, an institution or a family. An ownership period links one object to one owner. Its start and end are each a range of years, with a certainty level."),
("Slide 2 · about 25 s","Events are what happen to an object. Only an acquisition moves legal ownership. A loan moves custody, and a restoration is treatment. One sale can end the seller's period and start the buyer's."),
("Slide 3 · about 35 s","This is our bronze vase on test data. A family owned it until about 1920. It was sold in 1935 or 1937, confiscated from Becker in 1938, and after 1939 we have nothing until after the war. That gap is not stored; Query 1 calculates it. Over to Member 4, for the sources.")]

def b64(p): return 'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def tb(head,rows,w=None,raw=False):
    f=(lambda x:x) if raw else (lambda x:e(str(x)))
    cg='<colgroup>'+''.join(f'<col style="width:{x}%">' for x in w)+'</colgroup>' if w else ''
    return f"<table>{cg}<thead><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr></thead><tbody>"+''.join('<tr>'+''.join(f'<td>{f(c)}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
def hl(t):
    t=e(t,quote=False)
    return re.sub(r"(--[^\n]*)|\b(SELECT|FROM|WHERE|JOIN|LEFT|ON|WITH|RECURSIVE|UNION|ALL|AS|CASE|WHEN|THEN|ELSE|END|GROUP|ORDER|BY|HAVING|AND|OR|NOT|EXISTS|IS|NULL|OVER|PARTITION|ROWS|BETWEEN|UNBOUNDED|PRECEDING|DESC|IN|COUNT|DISTINCT|MAX|COALESCE|GREATEST|LEAST|STRING_AGG|CONCAT)\b",
      lambda m:f'<i>{m[1]}</i>' if m[1] else f'<b>{m[2]}</b>',t)
def fig(title,n,cap=''): return f"<section class='land'><h2>{title}</h2><img src='{b64(f'{D}/{n}.png')}'><p>{cap}</p></section>"
CSS="""@page{size:A4;margin:18mm 16mm;@bottom-right{content:"Page " counter(page) " of " counter(pages);font:9pt Carlito;color:#64748b}@top-right{content:"Museum Provenance · Member 3";font:9pt Carlito;color:#64748b}}
@page land{size:A4 landscape;margin:14mm}
body{font:11pt/1.4 Calibri,Carlito,Arial;color:#2b2f36;margin:0}h1{font-size:28pt;color:#1f3a5f;border-bottom:3px solid #b8943d;margin:0 0 6pt}
h2{font-size:18pt;color:#1f3a5f;margin:16pt 0 6pt;break-after:avoid}h3{font-size:14pt;color:#0f766e;margin:10pt 0 4pt;break-after:avoid}
table{width:100%;border-collapse:collapse;font-size:10pt;margin:4pt 0 8pt}thead{display:table-header-group}tr{break-inside:avoid}
th{background:#1f3a5f;color:#fff;text-align:left;padding:4pt 6pt}td{border:1px solid #dde3ea;padding:4pt 6pt;vertical-align:top;overflow-wrap:anywhere}tbody tr:nth-child(even){background:#f7f5ef}
pre{background:#f4f6f9;border-left:3px solid #0f766e;padding:8pt;font:8.5pt/1.35 'DejaVu Sans Mono',monospace;white-space:pre-wrap}pre b{color:#1f3a5f}pre i{color:#64748b}
.land{page:land;break-before:page;text-align:center}.land img{max-width:100%;max-height:155mm}.land h2{margin-top:0;text-align:left}dt{font-weight:700;color:#1f3a5f;margin-top:6pt}dd{margin:0 0 0 10pt}"""
def doc_html():
    h=[f"<meta charset='utf-8'><style>{CSS}</style><h1>Member 3 Technical Documentation</h1><p>Information Modeling · Museum Provenance · Owners, ownership periods and events</p>",
    "<h2>1. Scope and responsibilities</h2>",f"<p>{e(SCOPE)}</p>",tb(['ID','Task','Section'],[(a,b,'') and (a,b,s) for a,b,s in [(x[0],x[1],y) for x,y in zip(C.INTRO_TASKS,['2, 3, 4','3','4','5','7','7','Slides'])]],[10,75,15]),
    "<h2>2. PARTY hierarchy</h2><p>PARTY holds the common attributes. PERSON and INSTITUTION are mutually exclusive (party_type). FAMILY is a party_type value with no subtype table. CONSERVATOR is a role that a person or a studio may also play. Institution location (relationship #21, Member 1's model) appears as institution.location_id in the logical model.</p>",
    tb(['Entity','What makes an instance','Identifier','Attributes'],C.ENTITIES,[22,40,18,20]),
    "<h2>3. OWNERSHIP_PERIOD</h2>",tb(['Rule','Definition'],C.RULES,[22,78]),"<h3>Gaps and uncertainty</h3>",tb(['Term','Meaning'],DATES,[22,78]),
    "<h2>4. EVENT hierarchy</h2><p>EVENT is disjoint and total: exactly one of ACQUISITION (changes legal ownership), LOAN (temporary custody only) or RESTORATION (treatment only). Restoration and conservator are many-to-many through restoration_conservator.</p>",
    fig('Conceptual model (Crow’s Foot)','member3_crowsfoot'),fig('Conceptual model (Chen)','member3_chen'),
    "<h2>5. Relationships and cardinalities</h2><p>Every object may have zero or more periods and zero or more events.</p>",tb(['#','Relationship','First direction','Second direction','Type'],C.RELATIONSHIPS,[6,25,29,29,11]),
    "<h2>6. Logical relational model</h2><p>Underlined = primary key, italic = foreign key. ownership_period also has composite keys (start_event_id, object_id) and (end_event_id, object_id) → event.</p>"+tb(['Relation'],[(x,) for x in C.LOGICAL],raw=True),
    fig('Logical model: PARTY','logical_party'),fig('Logical model: OWNERSHIP_PERIOD','logical_ownership'),fig('Logical model: EVENT','logical_event'),
    "<h3>Integrity enforcement</h3>",tb(['Rule','Mechanism','Platform'],INTEGRITY,[50,26,24]),"<h3>Normalization</h3>",tb(['Form','Check'],NORM,[20,80]),
    "<h2>7. SQL queries (PostgreSQL)</h2><p>MariaDB versions are in sql/mariadb; only the aggregate functions differ.</p>","<h3>How Q1 works</h3>",tb(['Step','SQL','Meaning'],C.Q1,[15,35,50])]
    for t,n in QS: h.append(f"<h3>{t}</h3><pre>{hl(sql(n))}</pre>")
    for q,t,pts,exp in C.QUERIES: h.append(f"<h3>{q} explained</h3><ul>"+''.join(f'<li>{e(x)}</li>' for x in pts)+f"</ul><p>Expected on test data: {e(exp)}</p>")
    h+=["<h2>8. Edge cases and assumptions</h2><p>Overlaps are competing reconstructions. A long period hides a short one inside it. An object with no periods has a gap across the whole window. The vase timeline on the next page shows these on test data.</p>",
    fig('Vase timeline (test data)','vase_timeline'),
    "<h2>9. Testing</h2>",f"<p>{e(METHOD)} {sum(r[4]=='Pass' for r in testrows())} of {len(R)} passed.</p>",tb(['ID','Input scenario','Expected','Actual','Status'],testrows(),[7,27,27,30,9]),
    "<h2>10. Limitations and dependencies</h2><ul>"+''.join(f'<li>{e(x)}</li>' for x in LIMITS)+'</ul>',
    "<h2>11. Final technical decisions</h2>",tb(['Decision','Rejected','Why'],C.DECISIONS,[35,25,40]),"<h3>Corrections made</h3>",tb(['Problem','Why it matters','Correction'],C.FIXES,[34,33,33]),
    "<h2>Citation</h2><p>AI help (Claude, by Anthropic) was used to draft and test these definitions, diagrams and SQL. Add what you checked yourself.</p>"]
    return ''.join(h)
def pdf():
    from playwright.sync_api import sync_playwright
    open('/tmp/doc.html','w').write(doc_html())
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(); g.goto('file:///tmp/doc.html'); g.pdf(path=f'{ROOT}/docs/Member3_Technical_Documentation.pdf',prefer_css_page_size=True,print_background=True); b.close()
def word():
    import docx
    from docx.shared import Pt,Cm,RGBColor
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    d=docx.Document(); s=d.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width,s.page_height=Cm(29.7),Cm(21)
    for m in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(s,m,Cm(1.8))
    for n,sz in (('Normal',11),('Title',26),('Heading 1',18),('Heading 2',14)):
        st=d.styles[n]; st.font.name='Calibri'; st.font.size=Pt(sz)
        if n!='Normal': st.font.color.rgb=RGBColor(0x1f,0x3a,0x5f)
    fp=s.footer.paragraphs[0]; fp.alignment=2; fl=OxmlElement('w:fldSimple'); fl.set(qn('w:instr'),'PAGE'); fp._p.append(fl)
    def table(head,rows,w):
        t=d.add_table(rows=1,cols=len(head)); t.style='Light Grid Accent 1'; t.autofit=False
        for i,h in enumerate(head): t.rows[0].cells[i].text=h
        for r in rows:
            for c,v in zip(t.add_row().cells,r): c.text=str(v)
        for row in t.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for c,x in zip(row.cells,w): c.width=Cm(26*x/100)
        for col,x in zip(t.columns,w): col.width=Cm(26*x/100)
        h=OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(h)
        for row in t.rows:
            for c in row.cells:
                for r in c.paragraphs[0].runs: r.font.size=Pt(10)
    d.add_heading('Museum Provenance: Member 3 sections',0); d.add_paragraph(SCOPE)
    for h,head,rows,w in [('Entity classes',['Entity','What makes an instance','Identifier','Attributes'],C.ENTITIES,[22,40,18,20]),('Ownership period rules',['Rule','Definition'],C.RULES,[22,78]),
      ('Gaps and uncertainty',['Term','Meaning'],DATES,[22,78]),('Relationships',['#','Relationship','First direction','Second direction','Type'],C.RELATIONSHIPS,[6,25,29,29,11]),
      ('Design decisions',['Decision','Rejected','Why'],C.DECISIONS,[35,25,40]),('Integrity enforcement',['Rule','Mechanism','Platform'],INTEGRITY,[50,26,24]),('Normalization',['Form','Check'],NORM,[20,80])]:
        d.add_heading(h,1); table(head,rows,w)
    d.add_heading('Logical model',1); d.add_paragraph('Underlined = primary key, italic = foreign key.')
    for line in C.LOGICAL:
        p=d.add_paragraph(style='List Bullet'); u=it=False
        for part in re.split(r'(</?[ui]>)',line):
            if part in('<u>','</u>'): u=part=='<u>'
            elif part in('<i>','</i>'): it=part=='<i>'
            elif part: r=p.add_run(part); r.underline=u; r.italic=it
    for t,n,width in [('Conceptual E-R diagram','member3_crowsfoot',25),('Logical: PARTY','logical_party',None),('Logical: OWNERSHIP_PERIOD','logical_ownership',None),('Logical: EVENT','logical_event',None)]:
        d.add_page_break(); d.add_heading(t,1)
        if width: d.add_picture(f'{D}/{n}.png',width=Cm(width))
        else:
            from PIL import Image
            a,b=Image.open(f'{D}/{n}.png').size; d.add_picture(f'{D}/{n}.png',**({'width':Cm(25)} if a/b>25/14.5 else {'height':Cm(14.5)}))
    d.add_heading('Queries (PostgreSQL)',1)
    for t,n in QS[:5]:
        d.add_heading(t,2); r=d.add_paragraph().add_run(sql(n)); r.font.name='Consolas'; r.font.size=Pt(9)
    d.add_heading('Testing',1); d.add_paragraph(METHOD); table(['ID','Scenario','Status'],[(r[0],r[1],r[4]) for r in testrows()],[10,75,15])
    d.add_heading('Limitations',1)
    for x in LIMITS: d.add_paragraph(x,style='List Bullet')
    d.add_heading('Citation',1); d.add_paragraph('AI help (Claude, by Anthropic) was used to draft and test these sections. [Add what you checked and any other sources.]')
    d.save(f'{ROOT}/docs/Member3_Solution_Sections.docx')
def slides():
    from pptx import Presentation
    from pptx.util import Inches as I, Pt
    from pptx.dml.color import RGBColor as R_
    from pptx.enum.shapes import MSO_SHAPE as S
    NAVY,TEAL,GOLD,TXT,BG=(R_.from_string(x) for x in ('1F3A5F','0F766E','B8943D','2B2F36','F7F5EF'))
    P=Presentation(); P.slide_width,P.slide_height=I(13.333),I(7.5)
    def text(sh,lines,size,color,bold0=False):
        tf=sh.text_frame; tf.word_wrap=True
        for i,l in enumerate(lines):
            p=tf.paragraphs[0] if not i else tf.add_paragraph(); p.text=l; p.font.size=Pt(size); p.font.color.rgb=color; p.font.name='Calibri'; p.font.bold=bold0 and not i; p.space_after=Pt(8); p.alignment=2 if bold0 else 1
    def box(s,x,y,w,h,lines,fill=BG,color=TXT,size=20):
        b=s.shapes.add_shape(S.RECTANGLE,I(x),I(y),I(w),I(h)); b.fill.solid(); b.fill.fore_color.rgb=fill; b.line.fill.background(); text(b,lines,size,color,True)
    def slide(title):
        s=P.slides.add_slide(P.slide_layouts[5]); t=s.shapes.title; t.left,t.top,t.width,t.height=I(.7),I(.35),I(12),I(1); text(t,[title],32,NAVY,True); t.text_frame.paragraphs[0].alignment=1
        ln=s.shapes.add_shape(S.RECTANGLE,I(.8),I(1.35),I(1.6),I(.06)); ln.fill.solid(); ln.fill.fore_color.rgb=GOLD; ln.line.fill.background(); return s
    s=slide('Who owned it, and when?')
    for i,l in enumerate([['PARTY','Person, institution or family','Conservator is a role'],['OWNERSHIP_PERIOD','One object, one owner','Certainty level; ongoing or ended'],['Year ranges','start_from – start_to','end_from – end_to','“1935 or 1937” stays a range']]): box(s,.8+i*4,2,3.7,3.2,l)
    box(s,.8,5.6,11.7,1,['We store how unsure we are, not an invented date.'],NAVY,R_(255,255,255),24)
    s=slide('Only an acquisition changes the owner')
    box(s,4.4,1.8,4.5,1.1,['EVENT','One object, one year range'],NAVY,R_(255,255,255))
    for i,l in enumerate([['ACQUISITION','Changes legal ownership','Can end one period and start the next'],['LOAN','Temporary custody','Owner stays the same'],['RESTORATION','Treatment work','Many conservators, each with a role']]):
        c=s.shapes.add_connector(1,I(6.65),I(2.9),I(2.65+i*4),I(3.6)); c.line.color.rgb=NAVY
        box(s,.8+i*4,3.6,3.7,2.6,l,BG)
    s=slide('The vase: one definite gap, 1939–1945')
    s.shapes.add_picture(f'{D}/vase_timeline.png',I(.8),I(1.7),width=I(11.7))
    box(s,.8,6,11.7,.8,['Calculated by Q1, never stored (test data).'],NAVY,R_(255,255,255),20)
    s=slide('Backup: how Q1 finds a definite gap')
    rows=[('Step','Idea'),('Widen','Unknown start or end is treated as open'),('Frame','Markers just outside 1933 and 1945'),('Cover','Running MAX of all earlier end years'),('Report','Difference above 5 (team convention)'),('Separate','Uncertain cases go to Q1P')]
    g=s.shapes.add_table(len(rows),2,I(.8),I(1.8),I(11.7),I(4.5)).table; g.columns[0].width,g.columns[1].width=I(2.5),I(9.2)
    for r,row in enumerate(rows):
        for c,v in enumerate(row):
            cl=g.cell(r,c); cl.text=v; cl.fill.solid(); cl.fill.fore_color.rgb=NAVY if not r else BG; p=cl.text_frame.paragraphs[0]; p.font.size=Pt(20); p.font.color.rgb=R_(255,255,255) if not r else TXT
    P.save(f'{ROOT}/presentation/Member3_Slides.pptx')
if __name__=='__main__': pdf(); word(); slides()
