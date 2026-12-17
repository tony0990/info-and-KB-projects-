#!/usr/bin/env python3
"""Run the whole Museum Provenance database on SQL Server and save the outputs.

Rebuilds the database from this package, in order:
  02-database-design/01_schema.sql      (17 tables, keys, constraints)
  04-data-and-queries/02_sample_data.sql (integrated sample data)
  04-data-and-queries/03_queries.sql     (Q1-Q10 + Q2b)
  02-database-design/04_constraint_tests.sql (8 inserts that must fail)
then checks the row counts, the integrity rules the DDL cannot enforce,
and the negative cases (rows that must NOT appear), and writes
  04-data-and-queries/outputs/query_results.txt
  04-data-and-queries/outputs/constraint_tests.txt

Needs: SQL Server 2016+ (Express is fine), "ODBC Driver 17/18 for SQL Server",
and `pip install pyodbc`.
Run:   python verification/run_sqlserver.py [--server localhost] [--database MuseumProvenanceDB]
Exit code 0 only if every check passed.
"""
import argparse
import re
import sys
from pathlib import Path

import pyodbc

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "02-database-design"
DATA = ROOT / "04-data-and-queries"
OUT = DATA / "outputs"

TABLES = ["location", "party", "person", "institution", "conservator",
          "museum_object", "source", "event", "acquisition", "loan",
          "restoration", "exhibition", "ownership_period", "claim",
          "period_evidence", "loan_exhibition", "restoration_conservator"]

EXPECTED_COUNTS = {"location": 24, "party": 22, "person": 6, "institution": 13,
                   "conservator": 4, "museum_object": 33, "source": 15, "event": 36,
                   "acquisition": 15, "loan": 11, "restoration": 10, "exhibition": 15,
                   "ownership_period": 26, "claim": 38, "period_evidence": 29,
                   "loan_exhibition": 14, "restoration_conservator": 12}
EXPECTED_ROWS = {"Q1": 4, "Q2": 3, "Q2b": 11, "Q3": 6, "Q4": 6, "Q5": 3,
                 "Q6": 2, "Q7": 33, "Q8": 1, "Q9": 2, "Q10": 1}


def driver():
    names = [d for d in pyodbc.drivers() if "ODBC Driver" in d and "SQL Server" in d]
    if not names:
        sys.exit('Install "ODBC Driver 18 for SQL Server" (or 17) first.')
    return sorted(names)[-1]


def connect(server, database):
    cs = (f"DRIVER={{{driver()}}};SERVER={server};DATABASE={database};"
          "Trusted_Connection=yes;TrustServerCertificate=yes;")
    conn = pyodbc.connect(cs, autocommit=True)
    return conn


def batches(text):
    """Split a T-SQL script on GO lines, like SSMS and sqlcmd do."""
    return [b for b in re.split(r"(?im)^\s*GO\s*;?\s*$", text) if b.strip()]


def run_script(cur, path):
    messages = []
    for b in batches(path.read_text(encoding="utf-8-sig")):
        cur.execute(b)
        while True:
            messages += [m[1] for m in (cur.messages or [])]
            if not cur.nextset():
                break
    return messages


def clean_msg(m):
    # "[Microsoft][ODBC Driver 18 for SQL Server][SQL Server]PASS 1 - ..." -> "PASS 1 - ..."
    return re.sub(r"^(\[[^\]]+\])+", "", m).strip()


def split_queries(text):
    """[(label, sql)] using the PRINT '== Qx ==' markers in 03_queries.sql."""
    parts = re.split(r"PRINT '== (Q\w+) ==';", text)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]


def fmt_table(headers, rows):
    def cell(v):
        if v is None:
            return "NULL"
        if isinstance(v, bool):
            return "1" if v else "0"
        return str(v)
    cells = [[cell(v) for v in row] for row in rows]
    widths = [max([len(headers[i])] + [len(r[i]) for r in cells]) for i in range(len(headers))]
    line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    sep = "-+-".join("-" * w for w in widths)
    body = [" | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) for r in cells]
    return [line, sep, *body, f"({len(rows)} rows)"]


INTEGRITY = {
    "event without subtype row": """
        SELECT COUNT(*) FROM dbo.[event] e
        WHERE NOT EXISTS (SELECT 1 FROM dbo.acquisition a WHERE a.event_id=e.event_id)
          AND NOT EXISTS (SELECT 1 FROM dbo.loan l WHERE l.event_id=e.event_id)
          AND NOT EXISTS (SELECT 1 FROM dbo.restoration r WHERE r.event_id=e.event_id)""",
    "person/institution party without subtype row": """
        SELECT COUNT(*) FROM dbo.party p
        WHERE (p.party_type='PERSON' AND NOT EXISTS (SELECT 1 FROM dbo.person x WHERE x.party_id=p.party_id))
           OR (p.party_type='INSTITUTION' AND NOT EXISTS (SELECT 1 FROM dbo.institution x WHERE x.party_id=p.party_id))""",
    "family registered as conservator": """
        SELECT COUNT(*) FROM dbo.conservator c JOIN dbo.party p ON p.party_id=c.party_id
        WHERE p.party_type='FAMILY'""",
    "evidence linking claim and period of different objects": """
        SELECT COUNT(*) FROM dbo.period_evidence pe
        JOIN dbo.ownership_period op ON op.period_id=pe.period_id
        JOIN dbo.claim c ON c.claim_id=pe.claim_id
        WHERE op.object_id <> c.object_id""",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="localhost")
    ap.add_argument("--database", default="MuseumProvenanceDB")
    a = ap.parse_args()

    master = connect(a.server, "master")
    master.cursor().execute(f"IF DB_ID(N'{a.database}') IS NULL CREATE DATABASE [{a.database}];")
    master.close()

    conn = connect(a.server, a.database)
    cur = conn.cursor()
    version = cur.execute("SELECT @@VERSION").fetchone()[0].splitlines()[0].strip()

    for path in (DESIGN / "01_schema.sql", DATA / "02_sample_data.sql"):
        run_script(cur, path)
        print(f"loaded {path.relative_to(ROOT).as_posix()}")

    checks = []
    counts = {t: cur.execute(f"SELECT COUNT(*) FROM dbo.[{t}]").fetchone()[0] for t in TABLES}
    lines = ["Museum Provenance - query results (Q1-Q10 + Q2b)",
             f"Produced by an actual run on {version}",
             f"Database: {a.database}. Files: 02-database-design/01_schema.sql, "
             "04-data-and-queries/02_sample_data.sql and 03_queries.sql "
             "(verification/run_sqlserver.py).",
             "", "== Row counts =="]
    for t in TABLES:
        lines.append(f"{t}: {counts[t]}")
    checks.append(("row counts match the documented counts", counts == EXPECTED_COUNTS))
    lines.append("")

    results = {}
    for label, sql in split_queries((DATA / "03_queries.sql").read_text(encoding="utf-8-sig")):
        cur.execute(sql)
        headers = [d[0] for d in cur.description]
        rows = [tuple(r) for r in cur.fetchall()]
        results[label] = (headers, rows)
        lines += [f"== {label} ==", *fmt_table(headers, rows), ""]
        checks.append((f"{label} returns {EXPECTED_ROWS[label]} rows", len(rows) == EXPECTED_ROWS[label]))
        print(f"{label}: {len(rows)} rows")

    def acc(label):
        h, rows = results[label]
        i = h.index("accession_no")
        return {r[i] for r in rows}

    q3_pairs = {(r[1], r[5]) for r in results["Q3"][1]}
    q10_pairs = {(r[3], r[8]) for r in results["Q10"][1]}
    q7 = {r[0]: (r[2], r[3]) for r in results["Q7"][1]}
    checks += [
        ("Q1 excludes CMC-1008 gold pendant (overlapping periods)", "CMC-1008" not in acc("Q1")),
        ("Q1 excludes CMC-1003 marble head (continuous ownership)", "CMC-1003" not in acc("Q1")),
        ("Q2 excludes CMC-1005 silver bowl (parts in one place)", "CMC-1005" not in acc("Q2")),
        ("Q2 excludes M2-VASE-1 Member 2 vase (parts in one place)", "M2-VASE-1" not in acc("Q2")),
        ("Q2 includes STATUE-1 (parts at 3 institutions)", "STATUE-1" in acc("Q2")),
        ("Q3 excludes same-year handover claims 9/10 (ceramic plate 1936)", (9, 10) not in q3_pairs),
        ("Q3 excludes same-owner claims 1/4", (1, 4) not in q3_pairs),
        ("Q10 excludes overlapping range claim 16", all(16 not in p for p in q10_pairs)),
        ("Q7 vase = 4 loans / 6 exhibitions", q7.get("CMC-1001") == (4, 6)),
        ("Q7 never-loaned tablet = 0 / 0", q7.get("CMC-1011") == (0, 0)),
        ("Q7 mask = 2 loans / 3 exhibitions (touring + research loan)", q7.get("CMC-1010") == (2, 3)),
        ("Q8 only the vase (3 restorations, 2 conservators)",
         [(r[0], r[2], r[3]) for r in results["Q8"][1]] == [("CMC-1001", 3, 2)]),
    ]

    lines.append("== Integrity checks (must be 0) ==")
    for name, sql in INTEGRITY.items():
        n = cur.execute(sql).fetchone()[0]
        checks.append((f"integrity: {name}", n == 0))
        lines.append(f"{'PASS' if n == 0 else 'FAIL'}: {name} = {n}")
    lines += ["", "== Checks =="] + [f"{'PASS' if ok else 'FAIL'}: {n}" for n, ok in checks] + [""]

    OUT.mkdir(exist_ok=True)
    (OUT / "query_results.txt").write_text("\n".join(lines), encoding="utf-8")
    print("wrote 04-data-and-queries/outputs/query_results.txt")

    # Constraint tests: every marked INSERT must fail; the script prints PASS/FAIL and rolls back.
    msgs = [clean_msg(m) for m in run_script(cur, DESIGN / "04_constraint_tests.sql")]
    msgs = [m for m in msgs if m.startswith(("PASS", "FAIL"))]
    passes = sum(m.startswith("PASS") for m in msgs)
    checks.append(("8 constraint tests rejected", passes == 8 and len(msgs) == 8))
    left = cur.execute("SELECT COUNT(*) FROM dbo.party WHERE party_id >= 99000").fetchone()[0]
    checks.append(("constraint tests left no rows behind", left == 0))
    (OUT / "constraint_tests.txt").write_text("\n".join(
        ["Museum Provenance - constraint tests (8 statements that must fail)",
         f"Produced by an actual run on {version}",
         "File: 02-database-design/04_constraint_tests.sql (Member 5). All test rows are rolled back.",
         ""] + msgs + ["", f"{passes} of 8 rejected as expected."]) + "\n", encoding="utf-8")
    print("wrote 04-data-and-queries/outputs/constraint_tests.txt")
    conn.close()

    failed = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    if failed:
        sys.exit(f"{len(failed)} CHECK(S) FAILED")
    print(f"ALL {len(checks)} CHECKS PASSED")


if __name__ == "__main__":
    main()
