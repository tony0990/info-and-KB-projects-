#!/usr/bin/env python3
"""Reproduce the saved PostgreSQL outputs from this submission package.

Uses a throwaway PostgreSQL server (pip package `pgserver`). Loads
02-database-design/postgresql/01_schema.sql and
04-data-and-queries/postgresql/02_sample_data.sql, runs every query in
03_queries.sql, runs 04_constraint_tests.sql, checks the negative
cases, and writes 04-data-and-queries/outputs/query_results.txt and
constraint_tests.txt.

Setup (once):  python3 -m venv verification/.venv
               verification/.venv/bin/pip install pgserver psycopg2-binary
Run:           verification/.venv/bin/python verification/run_postgresql.py
"""
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "02-database-design" / "postgresql"
DATA = ROOT / "04-data-and-queries" / "postgresql"
OUT = ROOT / "04-data-and-queries" / "outputs"

TABLES = ["location", "party", "person", "institution", "conservator",
          "museum_object", "source", "event", "acquisition", "loan",
          "restoration", "exhibition", "ownership_period", "claim",
          "period_evidence", "loan_exhibition", "restoration_conservator"]


def split_queries(text):
    """Split 03_queries.sql on its section markers: [(label, sql), ...]."""
    parts = re.split(r"SELECT '== (Q\w+) ==' AS section;", text)
    # parts[0] is the header + Q1 comment; then label, body, label, body...
    queries = []
    for i in range(1, len(parts), 2):
        label, body = parts[i], parts[i + 1]
        # Drop the comment block of the NEXT query (it follows the ';').
        sql = body.split(";\n", 1)[0] + ";"
        queries.append((label, sql))
    return queries


def fmt_table(headers, rows):
    cells = [[("NULL" if v is None else str(v)) for v in row] for row in rows]
    widths = [max(len(headers[i]), *(len(r[i]) for r in cells)) if cells
              else len(headers[i]) for i in range(len(headers))]
    line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    sep = "-+-".join("-" * w for w in widths)
    body = [" | ".join(r[i].ljust(widths[i]) for i in range(len(headers)))
            for r in cells]
    return [line, sep, *body, f"({len(rows)} rows)"]


def main():
    # pgserver's bundled binaries need their sibling .libs on the path
    # on some installs (initdb fails to load libpq otherwise).
    import glob
    import site
    libs = glob.glob(str(Path(site.getsitepackages()[0]) / "*.libs"))
    if libs:
        os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(
            libs + [os.environ.get("LD_LIBRARY_PATH", "")])
    try:
        import pgserver
        import psycopg2
    except ImportError:
        sys.exit("Install first: pip install pgserver psycopg2-binary")

    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        server = pgserver.get_server(Path(tmp) / "pgdata")
        conn = psycopg2.connect(server.get_uri())
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT version()")
        version = cur.fetchone()[0]

        for path in (DESIGN / "01_schema.sql", DATA / "02_sample_data.sql"):
            cur.execute(path.read_text(encoding="utf-8"))
            print(f"loaded {path.relative_to(ROOT)}")

        counts = {}
        for t in TABLES:
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            counts[t] = cur.fetchone()[0]

        results = {}
        lines = [
            "Museum Provenance - query results (Q1-Q10 + Q2b)",
            f"Produced by an actual run on {version}",
            "Files: 02-database-design/postgresql/01_schema.sql, "
            "04-data-and-queries/postgresql/02_sample_data.sql and "
            "03_queries.sql (throwaway server via pip package pgserver).",
            "The sqlserver/ folders hold the same schema, data and query "
            "logic in T-SQL; on SQL Server the same rows must come back "
            "(is_ongoing shows as 1/0 instead of true/false).",
            "",
            "== Row counts ==",
        ]
        lines += [f"{t}: {counts[t]}" for t in TABLES]
        lines.append("")

        for label, sql in split_queries(
                (DATA / "03_queries.sql").read_text(encoding="utf-8")):
            cur.execute(sql)
            headers = [d.name for d in cur.description]
            rows = cur.fetchall()
            results[label] = (headers, rows)
            lines.append(f"== {label} ==")
            lines += fmt_table(headers, rows)
            lines.append("")
            print(label, len(rows), "rows")

        # ---- negative-case assertions (must NOT appear) ----
        def accession_rows(label):
            headers, rows = results[label]
            idx = headers.index("accession_no")
            return {r[idx] for r in rows}

        checks = []
        checks.append(("Q1 excludes CMC-1008 gold pendant "
                       "(overlapping periods)",
                       "CMC-1008" not in accession_rows("Q1")))
        checks.append(("Q1 excludes CMC-1003 marble head "
                       "(continuous ownership)",
                       "CMC-1003" not in accession_rows("Q1")))
        checks.append(("Q2 excludes CMC-1005 silver bowl "
                       "(parts in one place)",
                       "CMC-1005" not in accession_rows("Q2")))
        checks.append(("Q2 excludes M2-VASE-1 Member 2 vase "
                       "(parts in one place)",
                       "M2-VASE-1" not in accession_rows("Q2")))
        checks.append(("Q2 includes STATUE-1 (parts at 3 institutions)",
                       "STATUE-1" in accession_rows("Q2")))
        q3_pairs = {(r[1], r[5]) for r in results["Q3"][1]}
        checks.append(("Q3 excludes same-year handover claims 9/10 "
                       "(ceramic plate 1936)", (9, 10) not in q3_pairs))
        checks.append(("Q3 excludes same-owner claims 1/4",
                       (1, 4) not in q3_pairs))
        q10_pairs = {(r[3], r[8]) for r in results["Q10"][1]}
        checks.append(("Q10 excludes overlapping range claim 16",
                       all(16 not in p for p in q10_pairs)))
        q7 = {r[0]: (r[2], r[3]) for r in results["Q7"][1]}
        checks.append(("Q7 vase = 4 loans / 6 exhibitions",
                       q7.get("CMC-1001") == (4, 6)))
        checks.append(("Q7 never-loaned tablet = 0 / 0",
                       q7.get("CMC-1011") == (0, 0)))
        checks.append(("Q7 mask = 2 loans / 3 exhibitions "
                       "(touring + research loan)",
                       q7.get("CMC-1010") == (2, 3)))
        checks.append(("Q8 only the vase (3 restorations, 2 conservators)",
                       [(r[0], r[2], r[3]) for r in results["Q8"][1]]
                       == [("CMC-1001", 3, 2)]))

        # Integrity checks for rules the DDL cannot enforce alone
        # (event/party totality, evidence across objects, family
        # conservator) - each must return 0.
        integrity = {
            "event without subtype row": """
                SELECT COUNT(*) FROM event e
                WHERE NOT EXISTS (SELECT 1 FROM acquisition a WHERE a.event_id=e.event_id)
                  AND NOT EXISTS (SELECT 1 FROM loan l WHERE l.event_id=e.event_id)
                  AND NOT EXISTS (SELECT 1 FROM restoration r WHERE r.event_id=e.event_id)""",
            "person/institution party without subtype row": """
                SELECT COUNT(*) FROM party p
                WHERE (p.party_type='PERSON' AND NOT EXISTS
                         (SELECT 1 FROM person x WHERE x.party_id=p.party_id))
                   OR (p.party_type='INSTITUTION' AND NOT EXISTS
                         (SELECT 1 FROM institution x WHERE x.party_id=p.party_id))""",
            "family registered as conservator": """
                SELECT COUNT(*) FROM conservator c
                JOIN party p ON p.party_id=c.party_id
                WHERE p.party_type='FAMILY'""",
            "evidence linking claim and period of different objects": """
                SELECT COUNT(*) FROM period_evidence pe
                JOIN ownership_period op ON op.period_id=pe.period_id
                JOIN claim c ON c.claim_id=pe.claim_id
                WHERE op.object_id <> c.object_id""",
        }
        lines.append("== Integrity checks (must be 0) ==")
        for name, sql in integrity.items():
            cur.execute(sql)
            n = cur.fetchone()[0]
            ok = n == 0
            checks.append((f"integrity: {name}", ok))
            lines.append(f"{'PASS' if ok else 'FAIL'}: {name} = {n}")
            print(("PASS" if ok else "FAIL"), name, n)
        lines.append("")
        lines.append("== Negative-case checks ==")
        for name, ok in checks:
            lines.append(f"{'PASS' if ok else 'FAIL'}: {name}")
            print(("PASS" if ok else "FAIL"), name)
        lines.append("")

        (OUT / "query_results.txt").write_text(
            "\n".join(lines), encoding="utf-8")
        print("wrote 04-data-and-queries/outputs/query_results.txt")

        # ---- constraint tests (capture NOTICE output) ----
        conn.notices.clear()
        cur.execute((DESIGN / "04_constraint_tests.sql").read_text(
            encoding="utf-8"))
        notices = [n.strip() for n in conn.notices]
        clines = [
            "Museum Provenance - constraint tests (8 statements that "
            "must fail)",
            f"Produced by an actual run on {version}",
            "File: 02-database-design/postgresql/04_constraint_tests.sql "
            "(PostgreSQL translation of Member 5's tests; the sqlserver/ "
            "folder keeps Member 5's original, whose saved output shows "
            "the same 8 PASS lines on SQL Server).",
            "",
        ] + notices + [""]
        (OUT / "constraint_tests.txt").write_text(
            "\n".join(clines), encoding="utf-8")
        print("wrote 04-data-and-queries/outputs/constraint_tests.txt")
        for n in notices:
            print(n)

        conn.close()
        server.cleanup()

    if not all(ok for _, ok in checks):
        sys.exit("NEGATIVE-CASE CHECK FAILED - see 04-data-and-queries/outputs/query_results.txt")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
