import unittest
from demos.sql_pipeline import load, report


class TestSQLPipeline(unittest.TestCase):
    def test_reconciles_and_rejects(self):
        rows = [('1', 'North', '2026-01', 100),
                ('2', ' NORTH ', '2026-02', 150),
                ('1', 'North', '2026-02', 999),
                ('3', '', '2026-02', 40),
                ('4', 'South', '2026-13', 20),
                ('5', 'South', '2026-02', -1),
                ('6', 'South', 'abcd-02', 10)]
        db, accepted, rejected = load(rows)
        self.addCleanup(db.close)
        self.assertEqual((accepted, rejected), (2, 5))
        self.assertEqual(accepted + rejected, len(rows))
        self.assertEqual(report(db), [('north', '2026-01', 100, 1, None, None),
                                      ('north', '2026-02', 150, 1, 100, 50.0)])

    def test_zero_baseline(self):
        db, _, _ = load([('a', 'N', '2026-01', 0), ('b', 'N', '2026-02', 20)])
        self.addCleanup(db.close)
        self.assertIsNone(report(db)[1][-1])

    def test_empty(self):
        db, a, r = load([])
        self.addCleanup(db.close)
        self.assertEqual((a, r, report(db)), (0, 0, []))
