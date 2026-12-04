"""Small supervised retrieval experiment using invented catalogue data only.

This standalone portfolio exercise is not a neural model, nor a copy of
any employer training pipeline, dataset or weights.
"""
from dataclasses import dataclass
from difflib import SequenceMatcher
from math import exp, log1p
import json
import re


@dataclass(frozen=True)
class Item:
    key: str
    family: str
    name: str
    size: int


# Distinct families for training and held-out evaluation.
TRAIN = ("oat drink", "rice drink", "mint tea", "lemon tea",
         "cocoa powder", "milk powder", "apple juice", "lemon juice")
TEST = ("almond drink", "soy drink", "green tea", "black tea",
        "coffee powder", "coconut powder", "orange juice", "pear juice")


def make_catalog(families):
    return [Item(f"{family}-{size}", family, f"{family} {size} g", size)
            for family in families for size in (250, 500, 750)]


def query(item):
    words = item.family.split()
    return f"{' '.join(reversed(words))} pack {item.size}g"


def query_variants(item):
    first, category = item.family.split()
    alias = {"drink": "beverage", "tea": "infusion", "powder": "mix",
             "juice": "press"}[category]
    batch = {250: 500, 500: 750, 750: 250}[item.size]
    return (query(item), f"{first} {alias} {item.size} g batch {batch}",
            f"batch {batch} {category} {first} {item.size}g")


def tokens(s):
    return set(re.findall(r"[a-z]+|[0-9]+", s.lower()))


def features(text, candidate):
    a, b = tokens(text), tokens(candidate)
    aw, bw = {x for x in a if x.isalpha()}, {x for x in b if x.isalpha()}
    qa = re.search(r"(\d+)\s*g\b", text.lower())
    qb = re.search(r"(\d+)\s*g\b", candidate.lower())
    return (1.0, len(a & b) / max(1, len(a | b)),
            len(aw & bw) / max(1, len(aw | bw)),
            SequenceMatcher(None, text.lower(), candidate.lower()).ratio(),
            float(bool(qa and qb) and qa.group(1) == qb.group(1)))


def sigmoid(z):
    if z >= 0:
        return 1 / (1 + exp(-z))
    e = exp(z)
    return e / (1 + e)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def pairs(catalog):
    # For each item, include positive and every negative candidate.
    return [(features(text, cand.name), int(item.key == cand.key))
            for item in catalog for text in query_variants(item) for cand in catalog]


def loss(weights, rows):
    # Stable binary cross-entropy, class-balanced so positives matter.
    npos = sum(y for _, y in rows)
    nneg = len(rows) - npos
    if not npos or not nneg:
        raise ValueError("Both classes required")
    total = 0.0
    for x, y in rows:
        z = dot(weights, x)
        cost = max(z, 0) - y * z + log1p(exp(-abs(z)))
        total += cost / (2 * (npos if y else nneg))
    return total


def train(rows, steps=500, rate=1.5):
    if not rows or steps < 1 or rate <= 0:
        raise ValueError("Invalid training arguments")
    npos = sum(y for _, y in rows)
    nneg = len(rows) - npos
    if not npos or not nneg:
        raise ValueError("Both classes required")
    w = [0.0] * len(rows[0][0])
    for _ in range(steps):
        g = [0.0] * len(w)
        for x, y in rows:
            error = (sigmoid(dot(w, x)) - y) / (2 * (npos if y else nneg))
            for j, v in enumerate(x):
                g[j] += error * v
        w = [v - rate * grad for v, grad in zip(w, g)]
    return w


def evaluate(catalog, score, k=3):
    if not catalog or k < 1:
        raise ValueError("Nonempty catalogue and positive k required")
    hits = first = 0
    rr = 0.0
    examples = [(item, text) for item in catalog for text in query_variants(item)]
    for item, text in examples:
        ranked = sorted(catalog, key=lambda c: (-score(text, c.name), c.key))
        rank = next(i for i, c in enumerate(ranked, 1) if c.key == item.key)
        first += rank == 1
        hits += rank <= k
        rr += 1 / rank if rank <= k else 0
    n = len(examples)
    return {"queries": n, "accuracy_at_1": first / n,
            f"accuracy_at_{k}": hits / n, f"mrr_at_{k}": rr / n}


def experiment():
    train_catalog, test_catalog = make_catalog(TRAIN), make_catalog(TEST)
    rows = pairs(train_catalog)
    w = train(rows)
    return {
        "scope": "synthetic held-out families only",
        "train_families": len(TRAIN), "test_families": len(TEST),
        "training_pairs": len(rows),
        "initial_loss": loss([0.0] * len(w), rows),
        "trained_loss": loss(w, rows),
        "lexical_baseline": evaluate(test_catalog, lambda q, c: features(q, c)[1]),
        "quantity_rule_baseline": evaluate(test_catalog, lambda q, c: 2 * features(q, c)[4] + features(q, c)[1]),
        "trained_ranker": evaluate(test_catalog, lambda q, c: dot(w, features(q, c))),
    }


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
