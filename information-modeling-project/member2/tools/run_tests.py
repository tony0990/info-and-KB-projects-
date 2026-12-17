"""Loads the fixture into a fresh SQL Server test database (m2_test), runs Q2/Q2b/Q7 and the
checks, tests one constraint, and saves the output. SQL Server is the team's common DBMS.
Needs SQL Server 2016+, ODBC Driver 17/18 for SQL Server and `pip install pyodbc`.
Run: python tools/run_tests.py [--server localhost]"""
import re
import sys
from pathlib import Path

import pyodbc

ROOT = Path(__file__).resolve().parents[1]
SERVER = sys.argv[sys.argv.index("--server") + 1] if "--server" in sys.argv else "localhost"
DRV = sorted(d for d in pyodbc.drivers() if "ODBC Driver" in d and "SQL Server" in d)[-1]


def connect(db):
    return pyodbc.connect(f"DRIVER={{{DRV}}};SERVER={SERVER};DATABASE={db};"
                          "Trusted_Connection=yes;TrustServerCertificate=yes;", autocommit=True)


def run(cur, text):
    """Run every GO batch; return the last result set as (columns, rows)."""
    cols, rows = [], []
    for b in [b for b in re.split(r"(?im)^\s*GO\s*;?\s*$", text) if b.strip()]:
        cur.execute(b)
        while True:
            if cur.description:
                cols, rows = [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
            if not cur.nextset():
                break
    return cols, rows


m = connect("master")
m.cursor().execute("IF DB_ID('m2_test') IS NOT NULL BEGIN ALTER DATABASE m2_test SET SINGLE_USER "
                   "WITH ROLLBACK IMMEDIATE; DROP DATABASE m2_test; END; CREATE DATABASE m2_test;")
m.close()
cur = connect("m2_test").cursor()
version = cur.execute("SELECT @@VERSION").fetchone()[0].splitlines()[0].strip()
for f in ("00_fixture_schema.sql", "01_member2_sample_rows.sql"):
    run(cur, (ROOT / "sql" / f).read_text(encoding="utf-8"))
out, res = [f"{version}, fixture data (not the team's final sample data)"], {}
for f in ("q2", "q2b", "q7", "checks"):
    cols, rows = res[f] = run(cur, (ROOT / "sql" / f"{f}.sql").read_text(encoding="utf-8"))
    out += ["", f"== {f} ==", " | ".join(cols)] + [" | ".join("NULL" if v is None else str(v) for v in r) for r in rows]
q7 = {r[1]: r[2:] for r in res["q7"][1]}
assert [r[1:] for r in res["q2"][1]] == [("Statue", 3)]          # vase must not appear
assert len(res["q2b"][1]) == 4 and res["q2b"][1][-1][-1] is None  # arm: unknown holder
assert q7["Mask"] == (2, 3) and q7["Never-loaned tablet"] == (0, 0)
assert all(r[1] == 0 for r in res["checks"][1])
# constraint: a LOAN row cannot point at a non-LOAN event
cur.execute("INSERT INTO [event] VALUES (1999,30,'RESTORATION',2026,2026,NULL,NULL)")
try:
    cur.execute("INSERT INTO loan (event_id,lender_id,borrower_id) VALUES (1999,201,104)")
    raise SystemExit("constraint test FAILED")
except pyodbc.IntegrityError as e:
    msg = re.sub(r"\[[^\]]+\]", "", str(e.args[1])).split(". The conflict")[0].strip()
    out += ["", f"constraint test: loan on a RESTORATION event rejected ({msg})"]
out.append("ALL TESTS PASSED")
(ROOT / "outputs" / "query_results.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
