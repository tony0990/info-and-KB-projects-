"""Loads the fixture into an in-memory SQLite database, runs Q2/Q2b/Q7 and saves the output.
Run: python tools/run_tests.py"""
import sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(":memory:")
con.execute("PRAGMA foreign_keys = ON")
for f in ("00_fixture_schema.sql", "01_member2_sample_rows.sql"):
    con.executescript((ROOT/"sql"/f).read_text(encoding="utf-8"))
out, res = [f"SQLite {sqlite3.sqlite_version}, fixture data (not the team's final sample data)"], {}
for f in ("q2", "q2b", "q7", "checks"):
    cur = con.execute((ROOT/"sql"/f"{f}.sql").read_text(encoding="utf-8"))
    cols = [d[0] for d in cur.description]; rows = res[f] = cur.fetchall()
    out += ["", f"== {f} ==", " | ".join(cols)] + [" | ".join("NULL" if v is None else str(v) for v in r) for r in rows]
q7 = {r[1]: r[2:] for r in res["q7"]}
assert [r[1:] for r in res["q2"]] == [("Statue", 3)]           # vase must not appear
assert len(res["q2b"]) == 4 and res["q2b"][-1][-1] is None     # arm: unknown holder
assert q7["Mask"] == (2, 3) and q7["Never-loaned tablet"] == (0, 0)
assert all(r[1] == 0 for r in res["checks"])
# constraint: a LOAN row cannot point at a non-LOAN event
con.execute("INSERT INTO event VALUES (1999,30,'RESTORATION',2026,2026,NULL,NULL)")
try:
    con.execute("INSERT INTO loan (event_id,lender_id,borrower_id) VALUES (1999,201,104)")
    raise SystemExit("constraint test FAILED")
except sqlite3.IntegrityError as e:
    out += ["", f"constraint test: loan on a RESTORATION event rejected ({e})"]
out.append("ALL TESTS PASSED")
(ROOT/"outputs"/"query_results.txt").write_text("\n".join(out)+"\n", encoding="utf-8")
print("\n".join(out))
