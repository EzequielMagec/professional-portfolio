# Semantic product matching | NLP & Model Evaluation

## Problem

Match heterogeneous product descriptions to a canonical catalogue, where spelling variations and ambiguous descriptions make exact string matching insufficient.

## Approach

My professional work has included preparing paired examples, experimenting with multilingual sentence embeddings, model fine-tuning on Kaggle GPU infrastructure, ranking candidate matches and comparing retrieval performance with a baseline.

I focus on separate evaluation data, top-k retrieval metrics, error analysis, uncertainty and human review. Good retrieval does not by itself prove reliable automatic assignment.

## Public evidence

The [retrieval example](../demos/retrieval.py) is a small standalone TF-IDF baseline and ranking evaluation using fictional products. It illustrates the evaluation methodology, not the original neural model or its measured performance.

Employer data, trained weights, datasets and internal results remain private.
## Independent supervised experiment

[Open the synthetic notebook](../notebooks/semantic-matching-synthetic.ipynb) or run `python -m demos.supervised_matching`. The example was prepared for this portfolio with AI assistance. It uses a small logistic ranker (not neural fine-tuning), 1,728 fabricated training pairs and 72 held-out queries with disjoint product families. Query templates are shared across splits.

| Method | Top-1 | Top-3 | MRR@3 |
| --- | ---: | ---: | ---: |
| Token overlap | 77.78% | 100% | 0.889 |
| Quantity-aware deterministic rule | 100% | 100% | 1.000 |
| Trained ranker | 100% | 100% | 1.000 |

These are toy results, not employer metrics. Training lowers the loss but does not outperform the stronger rule. No claim is made about real-world accuracy or generalization. The notebook runs offline without credentials or external data.
