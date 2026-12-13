"""Logical (relational) diagrams with Graphviz."""
import os, subprocess
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','diagrams')
NAVY,TEAL,GREY='#1f3a5f','#0f766e','#64748b'
def node(n,cols,c=NAVY):
    r=''.join(f'<TR><TD ALIGN="LEFT" WIDTH="44"><FONT COLOR="#8a6d1d"><B>{k or " "}</B></FONT></TD><TD ALIGN="LEFT">{a}</TD></TR>' for k,a in cols)
    return f'{n} [label=<<TABLE BORDER="1" COLOR="{c}" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" BGCOLOR="white"><TR><TD COLSPAN="2" BGCOLOR="{c}"><FONT COLOR="white"><B>{n}</B></FONT></TD></TR>{r}</TABLE>>];\n'
ONE,OPT,MANY='teetee','teeodot','crowodot'
def edge(parent,child,label,p=ONE,c=MANY):   # parent above child
    return f'{parent} -> {child} [dir=both, arrowtail={p}, arrowhead={c}, label="  {label}  "];\n'
def draw(name,title,body,rank='TB'):
    src=f'''digraph G {{ graph [rankdir={rank}, nodesep=0.7, ranksep=1.0, fontname="Carlito", fontsize=20, labelloc=t, label="{title}", fontcolor="{NAVY}", pad=0.3, dpi=170];
node [shape=plain, fontname="Carlito", fontsize=14, fontcolor="#1e293b"]; edge [fontname="Carlito", fontsize=12, color="#475569", arrowsize=0.9];
{body} }}'''
    for fmt in ('png','svg'):
        subprocess.run(['dot',f'-T{fmt}','-o',os.path.join(D,f'{name}.{fmt}')],input=src,text=True,check=True)
def build():
    P,F='PK','FK'
    draw('logical_party','Logical model: PARTY hierarchy',
      node('party',[(P,'party_id'),('','name'),('','party_type')])+
      node('location',[(P,'location_id'),('','name')],GREY)+
      node('person',[('PK FK','party_id'),('FK','party_type = PERSON'),('','birth_year, death_year')],TEAL)+
      node('institution',[('PK FK','party_id'),('FK','party_type = INSTITUTION'),('','institution_type'),(F,'location_id')],TEAL)+
      node('conservator',[('PK FK','party_id'),('','specialty'),('','role: person or studio')],'#8a6d1d')+
      edge('party','person','is a (exclusive)',ONE,OPT)+edge('party','institution','is a (exclusive)',ONE,OPT)+
      edge('party','conservator','plays role (overlaps)',ONE,OPT)+edge('location','institution','is based at',OPT,MANY))
    draw('logical_ownership','Logical model: OWNERSHIP_PERIOD',
      node('museum_object',[(P,'object_id'),('','accession_no, title')],GREY)+node('party',[(P,'party_id'),('','name, party_type')])+
      node('event',[(P,'event_id'),(F,'object_id'),('','event_type')])+
      node('acquisition',[('PK FK','event_id'),('','method')])+
      node('ownership_period',[(P,'period_id'),(F,'object_id'),(F,'owner_id'),('','start_from, start_to'),('','end_from, end_to'),('','is_ongoing, certainty'),('FK UQ','start_event_id'),('FK UQ','end_event_id')],TEAL)+
      edge('museum_object','ownership_period','has')+edge('party','ownership_period','owns in')+
      edge('museum_object','event','undergoes')+edge('event','acquisition','is a',ONE,OPT)+
      edge('acquisition','ownership_period','starts',OPT,OPT)+edge('acquisition','ownership_period','ends',OPT,OPT),'LR')
    draw('logical_event','Logical model: EVENT hierarchy',
      node('museum_object',[(P,'object_id')],GREY)+node('event',[(P,'event_id'),(F,'object_id'),('','event_type'),('','year_from, year_to'),(F,'location_id')])+
      node('acquisition',[('PK FK','event_id'),('','method'),(F,'to_party_id'),(F,'from_party_id (optional)'),('','price_amount, currency')],TEAL)+
      node('loan',[('PK FK','event_id'),(F,'lender_id'),(F,'borrower_id'),('','insurance_value')],TEAL)+
      node('restoration',[('PK FK','event_id'),('','treatment'),('','condition_before, condition_after')],TEAL)+
      node('restoration_conservator',[('PK FK','event_id'),('PK FK','conservator_id'),('','role')],'#8a6d1d')+
      node('conservator',[('PK FK','party_id'),('','specialty')])+
      edge('museum_object','event','undergoes')+edge('event','acquisition','is a',ONE,OPT)+edge('event','loan','is a',ONE,OPT)+edge('event','restoration','is a',ONE,OPT)+
      edge('restoration','restoration_conservator','has')+edge('conservator','restoration_conservator','takes part'),'LR')
if __name__=='__main__': build()
