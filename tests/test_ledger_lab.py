import sqlite3
import unittest
from demos.ledger_lab import load, report


class LedgerLabTests(unittest.TestCase):
    def setUp(self):
        self.db = load()
        self.addCleanup(self.db.close)

    def test_partial_future_and_unpaid(self):
        rows = report(self.db, "2026-01-15")
        self.assertEqual(rows, [
            ("A01", "Harbour Foods", 12000, 6000, 6000, "overdue"),
            ("A02", "Harbour Foods", 8000, 0, 8000, "open"),
            ("B01", "Hill Traders", 5000, 5000, 0, "paid"),
            ("C01", "Coast Textiles", 3000, 3500, -500, "overpaid"),
        ])
        self.assertEqual(sum(r[4] for r in rows), 13500)

    def test_due_date_and_later_payment(self):
        self.assertEqual(report(self.db, "2026-01-20")[1][-1], "open")
        self.assertEqual(report(self.db, "2026-01-25")[0][-2:], (0, "paid"))
        self.assertEqual(report(self.db, "2026-01-25")[1][-2:], (8000, "overdue"))

    def test_empty_cutoff(self):
        self.assertEqual(report(self.db, "2025-12-31"), [])

    def test_future_invoice(self):
        self.assertEqual(report(self.db, "2026-02-10")[-1][-2:], (0, "paid"))

    def test_read_only(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("DELETE FROM invoice")

    def test_invalid_cutoff(self):
        for day in ("20260115", "2026-02-30", None):
            with self.subTest(day=day), self.assertRaises(ValueError):
                report(self.db, day)

    def test_orphan_or_early_payment(self):
        invoices = [("A", "Client", "2026-01-02", "2026-01-10", 100)]
        for p in (("P", "missing", "2026-01-03", 100), ("P", "A", "2026-01-01", 100)):
            with self.subTest(payment=p), self.assertRaises(ValueError):
                load(invoices, [p])

    def test_duplicate_payment(self):
        p = ("P", "A", "2026-01-03", 50)
        with self.assertRaises(sqlite3.IntegrityError):
            load([("A", "Client", "2026-01-02", "2026-01-10", 100)], [p,p])

    def test_non_integer_money(self):
        for amount in (1.5, True, 0, -1):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                load([("A", "Client", "2026-01-02", "2026-01-10", amount)], [])

    def test_due_before_issue(self):
        with self.assertRaises(sqlite3.IntegrityError):
            load([("A", "Client", "2026-01-02", "2026-01-01", 100)], [])
