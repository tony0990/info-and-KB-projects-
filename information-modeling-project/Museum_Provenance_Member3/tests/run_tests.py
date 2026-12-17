"""Member 3 fixture tests on SQL Server (the team's common DBMS).

Drops and recreates the test database m3_test, loads sql/01-03, runs every query file, checks
the expected rows, the Q1/Q1P gap scenarios T01-T12 and the inserts that must be rejected.
Writes tests/results.json, tests/query_output_sqlserver.txt and tests/TEST_RESULTS.md.

Needs: SQL Server 2016+ (Express is fine), ODBC Driver 17/18 for SQL Server, pip install pyodbc.
Run:   python tests/run_tests.py [--server localhost]
"""
import argparse
import glob
import json
import os
import re
import sys

import pyodbc

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DB = "m3_test"
N = None
# id, scenario, periods(start_from,start_to,end_from,end_to,ongoing), definite, possible  (gap = (from,to,diff,missing))
CASES = [
    ('T01', 'No ownership periods', [], [(1933, 1945, 12, 13)], []),
    ('T02', 'Adjacent periods', [(1900, 1900, 1938, 1938, 0), (1938, 1938, N, N, 1)], [], []),
    ('T03', 'Exactly 5 missing years (diff 6)', [(1900, 1900, 1935, 1935, 0), (1941, 1941, N, N, 1)], [(1935, 1941, 6, 5)], []),
    ('T04', 'Boundary difference 5 (4 missing)', [(1900, 1900, 1935, 1935, 0), (1940, 1940, N, N, 1)], [], []),
    ('T05', '6 missing years (diff 7)', [(1900, 1900, 1934, 1934, 0), (1941, 1941, N, N, 1)], [(1934, 1941, 7, 6)], []),
    ('T06', 'Long period covers a short one', [(1900, 1900, 1950, 1950, 0), (1934, 1934, 1935, 1935, 0), (1950, 1950, N, N, 1)], [], []),
    ('T07', 'Multiple overlaps, then a gap', [(1900, 1900, 1936, 1936, 0), (1930, 1930, 1938, 1938, 0), (1934, 1934, 1935, 1935, 0), (1945, 1945, N, N, 1)], [(1938, 1945, 7, 6)], []),
    ('T08', 'Unknown start', [(N, N, 1950, 1950, 0)], [], [(1933, 1945, 12, 13)]),
    ('T09', 'Unknown end, not ongoing', [(1930, 1930, N, N, 0)], [], [(1933, 1945, 12, 13)]),
    ('T10', 'Uncertain date ranges', [(1900, 1900, 1935, 1942, 0), (1943, 1943, N, N, 1)], [], [(1935, 1943, 8, 7)]),
    ('T11', 'Ongoing ownership', [(1930, 1930, N, N, 1)], [], []),
    ('T12', 'All dates unknown', [(N, N, N, N, 0)], [], [(1933, 1945, 12, 13)]),
]


def connect(server, database):
    drv = sorted(d for d in pyodbc.drivers() if "ODBC Driver" in d and "SQL Server" in d)[-1]
    return pyodbc.connect(f"DRIVER={{{drv}}};SERVER={server};DATABASE={database};"
                          "Trusted_Connection=yes;TrustServerCertificate=yes;", autocommit=True)


def batches(text):
    return [b for b in re.split(r"(?im)^\s*GO\s*;?\s*$", text) if b.strip()]


def cell(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    return str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="localhost")
    a = ap.parse_args()
    m = connect(a.server, "master")
    m.cursor().execute(f"IF DB_ID('{DB}') IS NOT NULL BEGIN ALTER DATABASE {DB} SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE {DB}; END; CREATE DATABASE {DB};")
    m.close()
    cur = connect(a.server, DB).cursor()
    version = cur.execute("SELECT @@VERSION").fetchone()[0].splitlines()[0].strip()

    def run(sql):
        """-> (ok, error text). Runs every GO batch; stops at the first error."""
        try:
            for b in batches(sql):
                cur.execute(b)
                while cur.nextset():
                    pass
            return True, ""
        except pyodbc.Error as e:
            return False, re.sub(r"^(\[[^\]]+\])+", "", str(e.args[1] if len(e.args) > 1 else e))

    def query(sql):
        """Last result set of a script as (headers, rows of strings)."""
        last = ([], [])
        for b in batches(sql):
            cur.execute(b)
            while True:
                if cur.description:
                    last = ([d[0] for d in cur.description], [[cell(v) for v in r] for r in cur.fetchall()])
                if not cur.nextset():
                    break
        return last

    def all_results(sql):
        out = []
        for b in batches(sql):
            cur.execute(b)
            while True:
                if cur.description:
                    out.append(([d[0] for d in cur.description], [[cell(v) for v in r] for r in cur.fetchall()]))
                if not cur.nextset():
                    break
        return out

    rd = lambda n: open(os.path.join(F, "sql", n), encoding="utf-8").read()
    rows = lambda n: query(rd(n))[1]

    base = ["01_schema.sql", "02_event_totality_trigger.sql", "03_test_data.sql"]
    for f in base:
        ok, err = run(rd(f))
        assert ok, (f, err)

    out = [f"Member 3 query output on {version}", ""]
    for f in sorted(glob.glob(os.path.join(F, "sql", "*.sql"))):
        n = os.path.basename(f)
        if n in base:
            continue
        out.append(f"== {n}")
        res = all_results(rd(n))
        for h, r in res:
            w = [max([len(h[i])] + [len(x[i]) for x in r]) for i in range(len(h))]
            out += [" | ".join(h[i].ljust(w[i]) for i in range(len(h))), "-+-".join("-" * x for x in w)]
            out += [" | ".join(x[i].ljust(w[i]) for i in range(len(h))) for x in r] + [f"({len(r)} rows)"]
        out.append("")

    results = {}

    def rec(cid, scen, exp, act):
        results[cid] = {"scen": scen, "exp": str(exp), "sqlserver": (str(act), exp == act)}

    rec('Q1', 'Team Q1 expected rows on base data', [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')],
        [(x[0], x[4]) for x in rows('04_q1_definite_gaps.sql')])
    rec('Q4', 'Vase: one row per period, evidence-less periods kept', ['1', '2', '3', '4', '5', '6'],
        [x[0] for x in rows('06_q4_provenance.sql')])
    rec('Q6', 'Confiscations: object and source party', [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')],
        [(x[0], x[4]) for x in rows('07_q6_confiscated.sql')])
    rec('Q8', 'Multiple conservators: events counted once (object, events, conservators)', [('CMC-1001', '3', '2')],
        [(x[0], x[2], x[3]) for x in rows('08_q8_restorations.sql')])
    q2 = rows('09_team_a_parts.sql')
    rec('QA', 'Parts at different institutions: object ids and part count', (['1', '4'], 6), (sorted({x[0] for x in q2}), len(q2)))
    rec('QB', 'Contradictory pairs, same-year handover excluded', [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')],
        [(x[1], x[4]) for x in rows('10_team_b_claim_pairs.sql')])
    rec('EV', 'Acquisition / loan / restoration rows present', [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']],
        query("SELECT event_type, COUNT(*) FROM [event] GROUP BY event_type ORDER BY event_type;")[1])

    s = ["SET XACT_ABORT ON; BEGIN TRANSACTION;"]
    pid = 1000
    for i, (cid, _, ps, _, _) in enumerate(CASES):
        oid = 200 + i
        s.append(f"INSERT INTO museum_object (object_id,accession_no,title,holder_id) VALUES ({oid},'{cid}','test',6);")
        for p in ps:
            pid += 1
            v = ",".join("NULL" if x is None else str(x) for x in p[:4])
            s.append(f"INSERT INTO ownership_period VALUES ({pid},{oid},6,{v},{p[4]},'PROBABLE',NULL,NULL);")
    ok, err = run("\n".join(s + ["COMMIT;"]))
    assert ok, err
    for n, k in (('04_q1_definite_gaps.sql', 3), ('05_q1p_possible_gaps.sql', 4)):
        got = rows(n)
        for c in CASES:
            act = [tuple(int(v) for v in x[2:6]) for x in got if x[0] == c[0]]
            rec(c[0] + ('' if k == 3 else 'p'), c[1] + (' [definite]' if k == 3 else ' [possible]'), c[k], act)

    ins = "INSERT INTO ownership_period VALUES (2000,{o},6,{d},{g},'PROBABLE',{s},{e});"
    NEG = [('N01', 'LOAN as start event', ins.format(o=1, d='1995,1995,NULL,NULL', g=0, s=8, e='NULL')),
           ('N02', 'RESTORATION as end event', ins.format(o=1, d='1900,1900,1962,1962', g=0, s='NULL', e=3)),
           ('N03', 'Acquisition row for a LOAN event', "INSERT INTO acquisition (event_id,method,to_party_id) VALUES (8,'GIFT',6);"),
           ('N04', 'Second, conflicting subtype row', "INSERT INTO loan (event_id,lender_id,borrower_id) VALUES (3,6,10);"),
           ('N05', 'Start event of another object', "INSERT INTO [event] (event_id,object_id,event_type) VALUES (90,2,'ACQUISITION'); INSERT INTO acquisition (event_id,method,to_party_id) VALUES (90,'GIFT',6); " + ins.format(o=3, d='1950,1950,NULL,NULL', g=0, s=90, e='NULL')),
           ('N06', 'Ongoing period with an end year', ins.format(o=3, d='1950,1950,1960,1960', g=1, s='NULL', e='NULL')),
           ('N07', 'start_from later than start_to', ins.format(o=3, d='1950,1940,NULL,NULL', g=0, s='NULL', e='NULL')),
           ('N08', 'Period ends before it starts', ins.format(o=3, d='1950,1950,1940,1940', g=0, s='NULL', e='NULL')),
           ('N10', 'PERSON row for an institution', "INSERT INTO person (party_id) VALUES (6);"),
           ('N11', 'Delete the subtype row of an existing event', "DELETE FROM loan WHERE event_id = 8;")]
    for cid, sc, sql in NEG:
        ok, _ = run("SET XACT_ABORT ON; BEGIN TRANSACTION;\n" + sql + "\nCOMMIT;")
        rec(cid, sc, 'rejected', 'accepted' if ok else 'rejected')
    # N09: SQL Server has no deferred triggers, so an event inserted without its subtype row is
    # caught by integrity check C1 (as on MariaDB before).
    run("INSERT INTO [event] (event_id,object_id,event_type) VALUES (91,1,'RESTORATION');")
    found = all_results(rd('11_integrity_checks.sql'))[0][1]  # C1 is the first check
    rec('N09', 'RESTORATION event with no subtype row', 'detected by check C1',
        'detected by check C1' if ['91', 'RESTORATION'] in found else 'not detected')
    results = {k: results[k] for k in [k for k in results if k[0] != 'N'] + sorted(k for k in results if k[0] == 'N')}

    json.dump({"dbms": version, "results": results, "outputs": {"sqlserver": "\n".join(out)}},
              open(os.path.join(F, "tests", "results.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(F, "tests", "query_output_sqlserver.txt"), "w", encoding="utf-8").write("\n".join(out))
    passed = sum(v["sqlserver"][1] for v in results.values())
    md = ["# Test cases and results", "",
          f"Executed on {version} against the test fixture (tests/run_tests.py). These are fixture results, "
          "not integration results. Gaps are written (from, to, difference, missing years). Ids ending in p test Q1P.",
          "", f"{passed} of {len(results)} passed.", "",
          "| ID | Input scenario | Expected | Actual (SQL Server) | Status |", "|---|---|---|---|---|"]
    md += [f"| {k} | {v['scen']} | {v['exp']} | {v['sqlserver'][0]} | {'Pass' if v['sqlserver'][1] else 'FAIL'} |" for k, v in results.items()]
    open(os.path.join(F, "tests", "TEST_RESULTS.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    bad = [k for k, v in results.items() if not v["sqlserver"][1]]
    print(f"{passed} of {len(results)} tests passed; failures: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
