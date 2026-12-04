"""Synthetic ETL into SQLite, with explicit rejection and reconciliation."""
import sqlite3

SCHEMA = """
CREATE TABLE sales(id TEXT PRIMARY KEY, region TEXT NOT NULL, period TEXT NOT NULL,
                   cents INTEGER NOT NULL CHECK(cents>=0));
CREATE TABLE rejected(id TEXT, reason TEXT NOT NULL);
"""
REPORT = """
WITH monthly AS (
 SELECT region, period, SUM(cents) AS cents, COUNT(*) AS records
 FROM sales GROUP BY region, period
), compared AS (
 SELECT *, LAG(cents) OVER(PARTITION BY region ORDER BY period) AS previous_cents
 FROM monthly
)
SELECT region, period, cents, records, previous_cents,
 CASE WHEN previous_cents > 0 THEN ROUND(100.0*(cents-previous_cents)/previous_cents,2)
 END AS growth_vs_previous_observed_period_pct
FROM compared ORDER BY region, period
"""


def load(rows):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    for record_id, region, period, cents in rows:
        try:
            if not isinstance(record_id, str) or not record_id.strip():
                raise ValueError("missing id")
            if not isinstance(region, str) or not region.strip():
                raise ValueError("missing region")
            year, month = period.split("-")
            if len(year) != 4 or not year.isdigit() or len(month) != 2 or not month.isdigit() or not (1 <= int(month) <= 12):
                raise ValueError("invalid period")
            if type(cents) is not int or cents < 0:
                raise ValueError("invalid amount")
            db.execute("INSERT INTO sales VALUES (?,?,?,?)",
                       (record_id.strip(), region.strip().lower(), period, cents))
        except (ValueError, AttributeError, sqlite3.IntegrityError) as exc:
            db.execute("INSERT INTO rejected VALUES (?,?)", (str(record_id), str(exc)))
    db.commit()
    accepted = db.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    rejected = db.execute("SELECT COUNT(*) FROM rejected").fetchone()[0]
    return db, accepted, rejected


def report(db):
    result = db.execute(REPORT).fetchall()
    total = db.execute("SELECT COALESCE(SUM(cents),0) FROM sales").fetchone()[0]
    assert sum(row[2] for row in result) == total
    return result


if __name__ == "__main__":
    sample = [("1", "North", "2026-01", 10000), ("2", "north", "2026-02", 13000),
              ("3", "South", "2026-01", 5000), ("1", "North", "2026-02", 99000),
              ("4", "South", "2026-02", -1)]
    db, accepted, rejected = load(sample)
    assert accepted + rejected == len(sample)
    print(f"Accepted {accepted}; rejected {rejected}")
    for row in report(db):
        print(row)
    db.close()

