# Query Seas | Interactive SQL learning

Personal software project in development. It explores teaching SQL through an interactive educational game, a SQLite-backed notebook, declarative learning cases and automated validation. Technical work includes Godot/GDScript and headless tests.

## Engineering questions

- Separate data, query contract and expected results from the visual game.
- Evaluate a query against multiple fixtures rather than rewarding an accidental match.
- Connect data quality, SQL and decision-making to a learning task.

## Independent demonstration

The [ledger investigation lab](../demos/ledger_lab.py) is a fictional example created for this public portfolio, not private game code. It shows invoice-grain aggregation, partial payments, an as-of date, unpaid invoices, overdue balances and reconciliation.

Run:

    python -m demos.ledger_lab
    python -m unittest discover -s tests -p test_ledger_lab.py -v

## Limitations

This is a description of a personal project in development, not a released educational product or evidence of learning outcomes. My role is project direction, technical requirements, AI-assisted development, supervision and validation. Proprietary implementation and game assets remain private. The example does not by itself establish advanced individual SQL proficiency.
