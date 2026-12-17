"""Member 4 query and constraint tests.

Runs the SQL Server (T-SQL) scripts in sql/ against a fresh test database
(m4_test, dropped and recreated) and checks Q3, Q5, Q9, Q10, the integrity
checks, and a set of inserts that must be rejected.

Requirements: SQL Server 2016+ (Express is fine), ODBC Driver 17/18 for
SQL Server, pip install pyodbc. SQL Server is the team's common DBMS.

Usage: python tests/run_tests.py [--server localhost]
Writes tests/results.json, tests/query_output_sqlserver.txt and tests/TEST_RESULTS.md.
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PG = os.path.join(ROOT, "sql")
TESTS = os.path.join(ROOT, "tests")

results = []


def record(test_id, scenario, expected, actual, passed):
    results.append({
        "id": test_id, "scenario": scenario,
        "expected": str(expected), "actual": str(actual),
        "status": "Pass" if passed else "FAIL",
    })
    print(f"{test_id}: {'Pass' if passed else 'FAIL'}  {scenario}")
    if not passed:
        print(f"   expected: {expected}\n   actual:   {actual}")


def main():
    try:
        import pyodbc
    except ImportError:
        sys.exit("Install the test dependency first: pip install pyodbc")
    server = sys.argv[sys.argv.index("--server") + 1] if "--server" in sys.argv else "localhost"
    drv = sorted(d for d in pyodbc.drivers() if "ODBC Driver" in d and "SQL Server" in d)[-1]

    def connect(db):
        return pyodbc.connect(f"DRIVER={{{drv}}};SERVER={server};DATABASE={db};"
                              "Trusted_Connection=yes;TrustServerCertificate=yes;", autocommit=True)

    # Fresh fixture: drop and recreate the test database, then schema + data.
    master = connect("master")
    master.cursor().execute("IF DB_ID('m4_test') IS NOT NULL BEGIN ALTER DATABASE m4_test SET SINGLE_USER "
                            "WITH ROLLBACK IMMEDIATE; DROP DATABASE m4_test; END; CREATE DATABASE m4_test;")
    master.close()
    conn = connect("m4_test")
    cur = conn.cursor()
    version = cur.execute("SELECT @@VERSION").fetchone()[0].splitlines()[0].strip()

    def batches(name):
        text = open(os.path.join(PG, name), encoding="utf-8").read()
        return [b for b in re.split(r"(?im)^\s*GO\s*;?\s*$", text) if b.strip()]

    def run_file(name):
        cols, rows = [], []
        for b in batches(name):
            cur.execute(b)
            while True:
                if cur.description:
                    cols, rows = [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
                if not cur.nextset():
                    break
        return cols, rows

    for name in ("01_schema.sql", "02_test_data.sql"):
        run_file(name)

    output_lines = []

    def capture(title, cols, rows):
        output_lines.append(f"== {title} ==")
        output_lines.append(" | ".join(cols))
        for r in rows:
            output_lines.append(" | ".join("" if v is None else ("1" if v is True else "0" if v is False else str(v)) for v in r))
        output_lines.append("")

    # ---- Q3: contradicting claim pairs -------------------------------------
    cols, rows = run_file("03_q3_contradicting_claims.sql")
    capture("Q3 contradicting claim pairs", cols, rows)
    pairs = [(r[1], r[5]) for r in rows]
    record("Q3", "Contradicting pairs (claim_a, claim_b)",
           [(1, 2), (2, 3), (2, 4), (5, 6), (5, 12), (7, 8)], pairs,
           pairs == [(1, 2), (2, 3), (2, 4), (5, 6), (5, 12), (7, 8)])
    record("Q3-N1", "Same-year handover (claims 9/10, plate 1936) excluded",
           "absent", "absent" if (9, 10) not in pairs else "present",
           (9, 10) not in pairs)
    record("Q3-N2", "Claim 11 (until about 1920) excluded; claim 12 (until 1930) paired with claim 5",
           "11 absent, (5, 12) present",
           f"11 {'absent' if all(11 not in p for p in pairs) else 'present'}, "
           f"(5, 12) {'present' if (5, 12) in pairs else 'absent'}",
           all(11 not in p for p in pairs) and (5, 12) in pairs)
    record("Q3-N3", "Same-owner claims 1/4 not paired",
           "absent", "absent" if (1, 4) not in pairs else "present",
           (1, 4) not in pairs)

    # ---- Q5: weakly documented periods --------------------------------------
    cols, rows = run_file("04_q5_weakly_documented.sql")
    capture("Q5 weakly documented periods", cols, rows)
    periods = [r[0] for r in rows]
    record("Q5", "Weak periods: 3 and 5 POSSIBLE-only, the rest have no evidence",
           [3, 5, 6, 8, 9, 10, 11, 16, 17], periods,
           periods == [3, 5, 6, 8, 9, 10, 11, 16, 17])

    # ---- Q9: contradicting accepted periods, reliability order ---------------
    cols, rows = run_file("05_q9_contradicting_accepted.sql")
    capture("Q9 claims contradicting accepted periods", cols, rows)
    q9 = [(r[3], r[7]) for r in rows]  # claim_id, reliability
    record("Q9", "Contradicting claims ordered MEDIUM before LOW",
           [(2, "MEDIUM"), (12, "LOW")], q9, q9 == [(2, "MEDIUM"), (12, "LOW")])

    # ---- Q10: two dates for one event ---------------------------------------
    cols, rows = run_file("06_q10_two_dates_one_event.sql")
    capture("Q10 two dates claimed for one event", cols, rows)
    q10 = [(r[3], r[8]) for r in rows]  # claim_a, claim_b
    record("Q10", "Vase sale 1935 vs 1937 reported",
           [(14, 15)], q10, q10 == [(14, 15)])
    record("Q10-N1", "Overlapping range claim 16 (1935-1937) excluded",
           "absent",
           "absent" if all(16 not in p for p in q10) else "present",
           all(16 not in p for p in q10))

    # ---- Integrity checks: every statement must return 0 rows ----------------
    sql = open(os.path.join(PG, "07_integrity_checks.sql")).read()
    statements = [s.strip() for s in sql.split(";") if "SELECT" in s.upper()]
    statements = ["\n".join(l for l in s.splitlines() if l.strip().upper() != "GO") for s in statements]
    # Strip comment lines so each statement is executable on its own.
    cleaned = []
    for s in statements:
        lines = [l for l in s.splitlines() if not l.strip().startswith("--")]
        cleaned.append("\n".join(lines))
    bad = []
    for i, stmt in enumerate(cleaned, 1):
        cur.execute(stmt)
        n = len(cur.fetchall())
        if n:
            bad.append((i, n))
    record("INT", f"Integrity checks C1-C5 ({len(cleaned)} statements) return 0 rows",
           "all zero", bad or "all zero", not bad)

    # ---- Negative inserts: each must be rejected -----------------------------
    negatives = [
        ("N01", "OWNERSHIP claim with an event_id as well",
         "INSERT INTO claim VALUES (901,1,1,'OWNERSHIP',2,9,1930,1930,1940,1940,'PROBABLE',NULL,NULL)"),
        ("N02", "EVENT claim with an owner as well",
         "INSERT INTO claim VALUES (902,1,1,'EVENT',2,9,1935,1935,NULL,NULL,'PROBABLE',NULL,NULL)"),
        ("N03", "OWNERSHIP claim with no owner",
         "INSERT INTO claim VALUES (903,1,1,'OWNERSHIP',NULL,NULL,1930,1930,1940,1940,'PROBABLE',NULL,NULL)"),
        ("N04", "Confidence outside the 4-level scale",
         "INSERT INTO claim VALUES (904,1,1,'OWNERSHIP',2,NULL,1930,1930,1940,1940,'SURELY',NULL,NULL)"),
        ("N05", "Reliability outside HIGH/MEDIUM/LOW",
         "INSERT INTO [source] VALUES (901,'Bad source','BOOK',NULL,2000,NULL,'VERY')"),
        ("N06", "Inverted claim start range (start_from > start_to)",
         "INSERT INTO claim VALUES (905,1,1,'OWNERSHIP',2,NULL,1940,1930,1950,1950,'PROBABLE',NULL,NULL)"),
        ("N07", "Impossible core (start_to > end_from)",
         "INSERT INTO claim VALUES (906,1,1,'OWNERSHIP',2,NULL,1930,1945,1940,1950,'PROBABLE',NULL,NULL)"),
        ("N08", "EVENT claim dating an event of a different object",
         "INSERT INTO claim VALUES (907,1,2,'EVENT',NULL,9,1935,1935,NULL,NULL,'PROBABLE',NULL,NULL)"),
        ("N09", "Duplicate period_evidence row",
         "INSERT INTO period_evidence VALUES (2,1,'SUPPORTS')"),
        ("N10", "Evidence stance outside SUPPORTS/CONTRADICTS",
         "INSERT INTO period_evidence VALUES (2,3,'MAYBE')"),
        ("N11", "Claim from a source that does not exist",
         "INSERT INTO claim VALUES (908,999,1,'OWNERSHIP',2,NULL,1930,1930,1940,1940,'PROBABLE',NULL,NULL)"),
        ("N12", "Ongoing period with an end year",
         "INSERT INTO ownership_period VALUES (901,1,6,2020,2020,2025,2025,1,'CERTAIN',NULL,NULL)"),
    ]
    for test_id, scenario, stmt in negatives:
        try:
            cur.execute(stmt)
            record(test_id, scenario, "rejected", "accepted", False)
        except Exception:
            record(test_id, scenario, "rejected", "rejected", True)

    passed = sum(1 for r in results if r["status"] == "Pass")
    print(f"\n{passed} of {len(results)} passed.")

    with open(os.path.join(TESTS, "results.json"), "w") as f:
        json.dump({"passed": passed, "total": len(results), "results": results}, f, indent=2)
    with open(os.path.join(TESTS, "query_output_sqlserver.txt"), "w", encoding="utf-8") as f:
        f.write(f"Member 4 query output on {version}\n\n" + "\n".join(output_lines))
    md = ["# Member 4 test cases and results", "",
          f"Executed on {version} against the Member 4 test fixture (`tests/run_tests.py`,",
          "fresh test database m4_test). These are fixture results, not integration results",
          "on the team database. SQL Server is the team's common DBMS.", "",
          f"**{passed} of {len(results)} passed.**", "",
          "| ID | Scenario | Expected | Actual | Status |", "|---|---|---|---|---|"]
    md += [f"| {r['id']} | {r['scenario']} | {r['expected']} | {r['actual']} | {r['status']} |" for r in results]
    with open(os.path.join(TESTS, "TEST_RESULTS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    conn.close()
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
