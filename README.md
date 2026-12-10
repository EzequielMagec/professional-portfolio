# Ezequiel García | Data, Applied AI & Automation

Data analyst with 4+ years of professional experience in data integration, ETL, process automation and business intelligence. Economist, with two completed master's degrees in Economics and Development and Finance and Banking, and doctoral studies in Economics in progress (University of Seville).

**Focus:** Python · SQL · pandas · ETL · Power BI · applied AI · model evaluation · quantitative research.

I combine business understanding with engineering and quantitative methods. My personal software projects are developed with AI assistance, technical supervision, testing and iterative validation.

## Find evidence by role

| Role | Case | Runnable example |
| --- | --- | --- |
| Data Analyst / BI | [Data engineering](cases/data-engineering.md) | [SQLite pipeline](demos/sql_pipeline.py) |
| Data Engineering / Automation | [Data quality](cases/data-engineering.md) | [Financial ledger](demos/ledger_lab.py) |
| Applied AI / NLP | [Semantic matching](cases/semantic-matching.md) | [Supervised notebook](notebooks/semantic-matching-synthetic.ipynb) |
| Economics / Finance | [Academic research](cases/academic-research.md) | [Ledger exercise](demos/ledger_lab.py) |

## Selected case studies / Proyectos

| Case study | Evidence and focus |
| --- | --- |
| [Data engineering & quality](cases/data-engineering.md) | ETL, APIs, validation, reporting |
| [Semantic product matching](cases/semantic-matching.md) | NLP, embeddings, fine-tuning, retrieval evaluation |
| [AUTO-5](cases/auto5.md) | Agent orchestration, review gates, execution controls |
| [MagecQR](cases/magecqr.md) | Django, PostgreSQL, SaaS, testing and deployment |
| [Query Seas](cases/query-seas.md) | Personal educational SQL project in development; SQLite, declarative tasks and tests |
| [TRADONG & H40](cases/quantitative-research.md) | Quantitative research, systematic simulation, ML |
| [PsicoMagec](cases/psicomagec.md) | Specialized workflow software, privacy, human review |
| [Academic research](cases/academic-research.md) | Energy economics, multi-criteria decision analysis |

## Reproducible examples

Small, standalone examples using exclusively synthetic data. They are newly authored illustrations, not copies of professional or proprietary software.

- [ETL and data quality](demos/etl.py)
- [Ranked retrieval and evaluation](demos/retrieval.py)
- [SQLite pipeline: validation, CTE, window functions and reconciliation](demos/sql_pipeline.py)
- [Offline agent workflow: attempt budget, validation and review gate](demos/agent_gate.py)
- [Supervised matching: training, disjoint holdout and two baselines](notebooks/semantic-matching-synthetic.ipynb)

Run with Python 3.11+ (standard library only):

```bash
python -m unittest discover -s tests -v
python -m demos.etl
python -m demos.retrieval
python -m demos.sql_pipeline
python -m demos.agent_gate
python -m demos.supervised_matching
python -m demos.ledger_lab
```

## Contact

[LinkedIn](https://www.linkedin.com/in/ezequielamisadai/) | [Portfolio en español](https://ezequielmagec.github.io/professional-portfolio/) | [English portfolio](https://ezequielmagec.github.io/professional-portfolio/en.html)

This portfolio deliberately excludes employer data, internal models, credentials, clinical records and proprietary source code. Case studies describe scope and methodology; no unverified business or investment performance is claimed.

*Based in Seville; open to relocation within Spain and on-site, hybrid or remote roles. Disponible para trasladarme dentro de España.*


The bilingual site is generated from a shared catalogue: python build_site.py; verify with python build_site.py --check. The financial ledger is fictional, not private game or employer code.
