"""Synthetic ETL: explicit rejection, decimal sums, deterministic output."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation


def transform(rows):
    totals = defaultdict(Decimal)
    seen = set()
    rejected = []
    for row in rows:
        try:
            record_id = row["id"].strip()
            group = row["group"].strip().lower()
            amount = Decimal(row["amount"])
            if not record_id or not group or not amount.is_finite() or amount < 0:
                raise ValueError("invalid fields")
            if record_id in seen:
                raise ValueError("duplicate id")
        except (KeyError, AttributeError, TypeError, InvalidOperation, ValueError):
            rejected.append(row)
            continue
        seen.add(record_id)
        totals[group] += amount
    return dict(sorted(totals.items())), rejected


if __name__ == "__main__":
    sample = [
        {"id": "A1", "group": "Retail", "amount": "10.10"},
        {"id": "A2", "group": "retail ", "amount": "2.20"},
        {"id": "A1", "group": "Retail", "amount": "99.00"},
        {"id": "A3", "group": "Wholesale", "amount": "bad"},
    ]
    totals, rejected = transform(sample)
    print("Totals:", totals)
    print("Rejected rows:", len(rejected))

