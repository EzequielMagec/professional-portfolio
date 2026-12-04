import unittest
from demos.supervised_matching import (
    TRAIN, TEST, make_catalog, pairs, loss, train, experiment, evaluate,
)


class TestSupervisedMatching(unittest.TestCase):
    def test_disjoint_families(self):
        self.assertFalse(set(TRAIN) & set(TEST))
        train_ids = {i.key for i in make_catalog(TRAIN)}
        self.assertFalse(train_ids & {i.key for i in make_catalog(TEST)})

    def test_training_reduces_objective(self):
        rows = pairs(make_catalog(TRAIN))
        w = train(rows, steps=80)
        self.assertLess(loss(w, rows), loss([0.0] * len(w), rows))
        self.assertEqual(w, train(rows, steps=80))

    def test_holdout_metrics(self):
        result = experiment()
        for name in ("lexical_baseline", "quantity_rule_baseline", "trained_ranker"):
            metrics = result[name]
            self.assertEqual(metrics["queries"], len(TEST) * 3 * 3)
            for metric in ("accuracy_at_1", "accuracy_at_3", "mrr_at_3"):
                self.assertGreaterEqual(metrics[metric], 0)
                self.assertLessEqual(metrics[metric], 1)
            self.assertLessEqual(metrics["accuracy_at_1"], metrics["accuracy_at_3"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            train([])
        with self.assertRaises(ValueError):
            evaluate([], lambda *_: 0)
    def test_notebook_matches_script(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        nb = json.loads((root / 'notebooks/semantic-matching-synthetic.ipynb').read_text(encoding='utf-8'))
        src = (root / 'demos/supervised_matching.py').read_text(encoding='utf-8').split('if __name__ == "__main__":')[0].strip()
        self.assertEqual(''.join(nb['cells'][1]['source']), src)
        self.assertEqual(nb['cells'][1]['outputs'], [])
