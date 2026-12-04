"""Toy lexical retrieval, not the proprietary trained embedding model."""
from collections import Counter
import math
import re


def tokens(text):
    return re.findall(r"\w+", text.lower())


class Index:
    def __init__(self, documents):
        self.documents = dict(documents)
        counts = [set(tokens(t)) for t in self.documents.values()]
        self.idf = {
            w: math.log((len(counts) + 1) / (1 + sum(w in c for c in counts))) + 1
            for w in set().union(*counts)
        }
        self.vectors = {k: self.vector(t) for k, t in self.documents.items()}

    def vector(self, text):
        v = {w: n * self.idf[w] for w, n in Counter(tokens(text)).items() if w in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values()))
        return {w: x / norm for w, x in v.items()} if norm else {}

    def rank(self, query):
        q = self.vector(query)
        scores = {k: sum(q.get(w, 0) * x for w, x in v.items()) for k, v in self.vectors.items()}
        return sorted(scores, key=lambda k: (-scores[k], k))


def evaluate(index, queries, k=3):
    if k < 1 or not queries:
        raise ValueError("positive k and nonempty queries required")
    hits = reciprocal = 0
    for query, correct in queries:
        ranking = index.rank(query)[:k]
        if correct in ranking:
            hits += 1
            reciprocal += 1 / (ranking.index(correct) + 1)
    return {"hit_rate": hits / len(queries), "mrr": reciprocal / len(queries)}


if __name__ == "__main__":
    index = Index({"A": "red cotton shirt", "B": "blue wool coat", "C": "green tea box"})
    queries = [("cotton shirt red", "A"), ("tea green", "C"), ("blue coat", "B")]
    print("Synthetic examples only:", evaluate(index, queries, k=1))

