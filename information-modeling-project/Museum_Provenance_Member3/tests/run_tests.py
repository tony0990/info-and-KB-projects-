import subprocess, glob
import os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def run(db,sql):
    cmd=['su','postgres','-c',f'psql -q -v ON_ERROR_STOP=1 -d {db} -P footer=off'] if db.startswith('pg') else ['mariadb',db]+['-t']
    p=subprocess.run(cmd,input=sql,capture_output=True,text=True); return p.returncode,(p.stdout+p.stderr).strip()
def rows(db,sql):
    if db.startswith('pg'):
        cmd=['su','postgres','-c',f"psql -qtA -F'|' -v ON_ERROR_STOP=1 -d {db}"]
    else: cmd=['mariadb','-N','-B',db]
    p=subprocess.run(cmd,input=sql,capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    return [l.split('|' if db.startswith('pg') else '\t') for l in p.stdout.strip().splitlines()]
def rd(d,n): return open(f'{F}/sql/{d}/{n}').read()
# id, scenario, periods(start_from,start_to,end_from,end_to,ongoing), definite, possible  (gap = (from,to,diff,missing))
N=None
CASES=[
 ('T01','No ownership periods',[],[(1933,1945,12,13)],[]),
 ('T02','Adjacent periods',[(1900,1900,1938,1938,0),(1938,1938,N,N,1)],[],[]),
 ('T03','Exactly 5 missing years (diff 6)',[(1900,1900,1935,1935,0),(1941,1941,N,N,1)],[(1935,1941,6,5)],[]),
 ('T04','Boundary difference 5 (4 missing)',[(1900,1900,1935,1935,0),(1940,1940,N,N,1)],[],[]),
 ('T05','6 missing years (diff 7)',[(1900,1900,1934,1934,0),(1941,1941,N,N,1)],[(1934,1941,7,6)],[]),
 ('T06','Long period covers a short one',[(1900,1900,1950,1950,0),(1934,1934,1935,1935,0),(1950,1950,N,N,1)],[],[]),
 ('T07','Multiple overlaps, then a gap',[(1900,1900,1936,1936,0),(1930,1930,1938,1938,0),(1934,1934,1935,1935,0),(1945,1945,N,N,1)],[(1938,1945,7,6)],[]),
 ('T08','Unknown start',[(N,N,1950,1950,0)],[],[(1933,1945,12,13)]),
 ('T09','Unknown end, not ongoing',[(1930,1930,N,N,0)],[],[(1933,1945,12,13)]),
 ('T10','Uncertain date ranges',[(1900,1900,1935,1942,0),(1943,1943,N,N,1)],[],[(1935,1943,8,7)]),
 ('T11','Ongoing ownership',[(1930,1930,N,N,1)],[],[]),
 ('T12','All dates unknown',[(N,N,N,N,0)],[],[(1933,1945,12,13)]),
]
def setup_cases():
    s=['BEGIN;']; pid=1000
    for i,(cid,_,ps,_,_) in enumerate(CASES):
        oid=200+i; s.append(f"INSERT INTO museum_object (object_id,accession_no,title,holder_id) VALUES ({oid},'{cid}','test',6);")
        for a,b,c,d,o in ps:
            pid+=1; v=','.join('NULL' if x is None else str(x) for x in (a,b,c,d))
            s.append(f"INSERT INTO ownership_period VALUES ({pid},{oid},6,{v},{'TRUE' if o else 'FALSE'},'PROBABLE',NULL,NULL);")
    return '\n'.join(s+['COMMIT;'])
results={}; outputs={}
def rec(cid,scen,exp,act,db): results.setdefault(cid,{'scen':scen,'exp':str(exp)})[db]=(str(act),exp==act)
for db,d in (('pg_m3','postgresql'),('my_m3','mariadb')):
    if db.startswith('pg'):
        for x in ('pg_m3',): subprocess.run(['su','postgres','-c',f'dropdb --if-exists {x}; createdb {x}'],check=True,capture_output=True)
    else: subprocess.run(['mariadb','-e',f'DROP DATABASE IF EXISTS {db}; CREATE DATABASE {db}'],check=True)
    files=['01_schema.sql']+(['02_event_totality_trigger.sql'] if db.startswith('pg') else [])+['03_test_data.sql']
    for f in files:
        rc,o=run(db,rd(d,f)); assert rc==0,(db,f,o)
    out=''
    for f in sorted(glob.glob(f'{F}/sql/{d}/*.sql'))[len(files):]:
        n=f.split('/')[-1]; rc,o=run(db,rd(d,n)); assert rc==0,(db,n,o); out+=f'== {n}\n{o or "(0 rows)"}\n\n'
    outputs[d]=out
    # query-level expectations on the base data
    r=lambda n:rows(db,rd(d,n))
    rec('Q1','Team Q1 expected rows on base data',[('CMC-1009','12'),('CMC-1006','12'),('CMC-1002','7'),('CMC-1001','6')],[(x[0],x[4]) for x in r('04_q1_definite_gaps.sql')],db)
    q4=r('06_q4_provenance.sql')
    rec('Q4','Vase: one row per period, evidence-less periods kept',['1','2','3','4','5','6'],[x[0] for x in q4],db)
    rec('Q6','Confiscations: object and source party',[('CMC-1001','Becker'),('CMC-1008','Ludwig Kaufmann')],[(x[0],x[4]) for x in r('07_q6_confiscated.sql')],db)
    rec('Q8','Multiple conservators: events counted once (object, events, conservators)',[('CMC-1001','3','2')],[(x[0],x[2],x[3]) for x in r('08_q8_restorations.sql')],db)
    q2=r('09_team_a_parts.sql')
    rec('QA','Parts at different institutions: object ids and part count',(['1','4'],6),(sorted({x[0] for x in q2}),len(q2)),db)
    rec('QB','Contradictory pairs, same-year handover excluded',[('1','2'),('2','3'),('2','4'),('5','6'),('7','8')],[(x[1],x[4]) for x in r('10_team_b_claim_pairs.sql')],db)
    rec('EV','Acquisition / loan / restoration rows present',[['ACQUISITION','3'],['LOAN','1'],['RESTORATION','4']],rows(db,"SELECT event_type, COUNT(*) FROM event GROUP BY event_type ORDER BY event_type;"),db)
    rc,o=run(db,setup_cases()); assert rc==0,o
    for n,k in (('04_q1_definite_gaps.sql',3),('05_q1p_possible_gaps.sql',4)):
        got=r(n)
        for c in CASES:
            act=[tuple(int(v) for v in x[2:6]) for x in got if x[0]==c[0]]
            rec(c[0]+('' if k==3 else 'p'),c[1]+(' [definite]' if k==3 else ' [possible]'),c[k],act,db)
    ins="INSERT INTO ownership_period VALUES (2000,{o},6,{d},{g},'PROBABLE',{s},{e});"
    NEG=[('N01','LOAN as start event',ins.format(o=1,d='1995,1995,NULL,NULL',g='FALSE',s=8,e='NULL')),
     ('N02','RESTORATION as end event',ins.format(o=1,d='1900,1900,1962,1962',g='FALSE',s='NULL',e=3)),
     ('N03','Acquisition row for a LOAN event',"INSERT INTO acquisition (event_id,method,to_party_id) VALUES (8,'GIFT',6);"),
     ('N04','Second, conflicting subtype row',"INSERT INTO loan (event_id,lender_id,borrower_id) VALUES (3,6,10);"),
     ('N05','Start event of another object',"INSERT INTO event (event_id,object_id,event_type) VALUES (90,2,'ACQUISITION'); INSERT INTO acquisition (event_id,method,to_party_id) VALUES (90,'GIFT',6); "+ins.format(o=3,d='1950,1950,NULL,NULL',g='FALSE',s=90,e='NULL')),
     ('N06','Ongoing period with an end year',ins.format(o=3,d='1950,1950,1960,1960',g='TRUE',s='NULL',e='NULL')),
     ('N07','start_from later than start_to',ins.format(o=3,d='1950,1940,NULL,NULL',g='FALSE',s='NULL',e='NULL')),
     ('N08','Period ends before it starts',ins.format(o=3,d='1950,1950,1940,1940',g='FALSE',s='NULL',e='NULL')),
     ('N09','RESTORATION event with no subtype row',"INSERT INTO event (event_id,object_id,event_type) VALUES (91,1,'RESTORATION');"),
     ('N10','PERSON row for an institution',"INSERT INTO person (party_id) VALUES (6);")]
    for cid,sc,sql in NEG:
        rc,o=run(db,'BEGIN;\n'+sql+'\nCOMMIT;') if cid!='N09' else run(db,sql)
        exp='rejected'; act='rejected' if rc else 'accepted'
        if cid=='N09' and not db.startswith('pg'):
            found=rows(db,rd(d,'11_integrity_checks.sql'))
            exp='detected by check C1'; act='detected by check C1' if ['91','RESTORATION'] in found else act
        results.setdefault(cid,{'scen':sc,'exp':'rejected (MariaDB N09: detected by C1)' if cid=='N09' else 'rejected'})[db]=(act,exp==act)
import json; json.dump({'results':results,'outputs':outputs},open(f'{F}/tests/results.json','w'))
bad={k:v for k,v in results.items() if not(v['pg_m3'][1] and v['my_m3'][1])}
print(len(results),'tests; failures:',bad)
for d in outputs: open(f'{F}/tests/query_output_{d}.txt','w').write(outputs[d])
