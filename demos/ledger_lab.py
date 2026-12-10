"""Independent fictional invoice ledger; not employer data or game code."""
from datetime import date
import sqlite3

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE invoice (
 id TEXT PRIMARY KEY NOT NULL, client TEXT NOT NULL,
 issued TEXT NOT NULL, due TEXT NOT NULL CHECK(due>=issued),
 amount_cents INTEGER NOT NULL CHECK(amount_cents>0)
);
CREATE TABLE payment (
 id TEXT PRIMARY KEY NOT NULL,
 invoice_id TEXT NOT NULL REFERENCES invoice(id),
 paid_on TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents>0)
);
"""
INVOICES = (
 ("A01", "Harbour Foods", "2026-01-01", "2026-01-10", 12000),
 ("A02", "Harbour Foods", "2026-01-03", "2026-01-20", 8000),
 ("B01", "Hill Traders", "2026-01-05", "2026-01-10", 5000),
 ("C01", "Coast Textiles", "2026-01-08", "2026-01-30", 3000),
 ("D01", "Future Market", "2026-02-01", "2026-02-10", 4000),
)
PAYMENTS = (
 ("P01", "A01", "2026-01-04", 4000),
 ("P02", "A01", "2026-01-09", 2000),
 ("P03", "A01", "2026-01-25", 6000),
 ("P04", "B01", "2026-01-10", 5000),
 ("P05", "C01", "2026-01-11", 3500),
 ("P06", "D01", "2026-02-05", 4000),
)
REPORT = """
WITH eligible AS (
 SELECT * FROM invoice WHERE issued <= :as_of
), paid AS (
 SELECT p.invoice_id, SUM(p.amount_cents) AS paid_cents
 FROM payment p JOIN eligible i ON i.id=p.invoice_id
 WHERE p.paid_on<=:as_of GROUP BY p.invoice_id
), balances AS (
 SELECT i.id,i.client,i.due,i.amount_cents,
 COALESCE(p.paid_cents,0) AS paid_cents,
 i.amount_cents-COALESCE(p.paid_cents,0) AS balance_cents
 FROM eligible i LEFT JOIN paid p ON i.id=p.invoice_id
)
SELECT id,client,amount_cents,paid_cents,balance_cents,
 CASE WHEN balance_cents<0 THEN 'overpaid'
 WHEN balance_cents=0 THEN 'paid'
 WHEN due<:as_of THEN 'overdue' ELSE 'open' END AS status
FROM balances ORDER BY id
"""


def iso(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Canonical YYYY-MM-DD date required")
    return value


def money(value):
    if type(value) is not int or value <= 0:
        raise ValueError("Positive integer cents required")
    return value


def identifier(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("Nonempty canonical identifier required")
    return value


def load(invoices=INVOICES, payments=PAYMENTS):
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        for key, client, issued, due, amount in invoices:
            db.execute("INSERT INTO invoice VALUES (?,?,?,?,?)",
                       (identifier(key), identifier(client), iso(issued), iso(due), money(amount)))
        for key, inv, paid_on, amount in payments:
            issued = db.execute("SELECT issued FROM invoice WHERE id=?", (inv,)).fetchone()
            if issued is None or iso(paid_on) < issued[0]:
                raise ValueError("Payment must refer to an issued invoice")
            db.execute("INSERT INTO payment VALUES (?,?,?,?)",
                       (identifier(key), identifier(inv), paid_on, money(amount)))
        db.commit()
        db.execute("PRAGMA query_only=ON")
        return db
    except Exception:
        db.close()
        raise


def report(db, as_of):
    as_of = iso(as_of)
    rows = db.execute(REPORT, {"as_of": as_of}).fetchall()
    billed = db.execute("SELECT COALESCE(SUM(amount_cents),0) FROM invoice WHERE issued<=?", (as_of,)).fetchone()[0]
    paid = db.execute("""SELECT COALESCE(SUM(p.amount_cents),0)
       FROM payment p JOIN invoice i ON i.id=p.invoice_id
       WHERE i.issued<=? AND p.paid_on<=?""", (as_of, as_of)).fetchone()[0]
    if (sum(r[2] for r in rows), sum(r[3] for r in rows), sum(r[4] for r in rows)) != (billed, paid, billed-paid):
        raise ValueError("Ledger reconciliation failed")
    return rows


if __name__ == "__main__":
    db = load()
    try:
        rows = report(db, "2026-01-15")
        print("Fictional ledger as of 2026-01-15 (integer cents)")
        for row in rows:
            print(row)
        print("Billed:", sum(r[2] for r in rows), "Paid:", sum(r[3] for r in rows),
              "Net balance:", sum(r[4] for r in rows))
    finally:
        db.close()
