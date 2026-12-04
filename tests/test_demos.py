import unittest
from decimal import Decimal
from demos.etl import transform
from demos.retrieval import Index, evaluate


class TestETL(unittest.TestCase):
    def test_exact_decimal_totals(self):
        rows = [{"id": "1", "group": "A", "amount": "0.1"},
                {"id": "2", "group": "a", "amount": "0.2"}]
        self.assertEqual(transform(rows), ({"a": Decimal("0.3")}, []))

    def test_invalid_and_duplicate_rows(self):
        rows = [{"id": "1", "group": "A", "amount": "1"},
                {"id": "1", "group": "A", "amount": "2"},
                {"id": "2", "group": "A", "amount": "NaN"},
                {"id": "3", "group": "", "amount": "1"},
                {"id": "4", "group": "A", "amount": "-1"},
                {}]
        totals, rejected = transform(rows)
        self.assertEqual(totals, {"a": Decimal("1")})
        self.assertEqual(len(rejected), 5)

    def test_repeatable(self):
        rows = [{"id": "1", "group": "a", "amount": "2"}]
        self.assertEqual(transform(rows), transform(rows))


class TestRetrieval(unittest.TestCase):
    def setUp(self):
        self.index = Index({"A": "red cotton shirt", "B": "blue wool coat"})

    def test_matching(self):
        self.assertEqual(self.index.rank("wool coat")[0], "B")

    def test_metrics_and_cutoff(self):
        queries = [("red shirt", "A"), ("red shirt", "B")]
        self.assertEqual(evaluate(self.index, queries, 1), {"hit_rate": 0.5, "mrr": 0.5})
        self.assertEqual(evaluate(self.index, queries, 2), {"hit_rate": 1.0, "mrr": 0.75})

    def test_invalid_evaluation(self):
        with self.assertRaises(ValueError):
            evaluate(self.index, [], 1)

