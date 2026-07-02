"""Import legacy data from the static site's embedded JSON.

Usage:
    python seed.py legacy_data.json

Where legacy_data.json is the contents of the <script id="parts-data">
block from the old index.html. Invoices are deduplicated on
(source, invoice_no, chassis); group/exact keys are recomputed with the
current normaliser rather than trusting the baked-in ones.
"""

import json
import sys

from app.database import Base, SessionLocal, engine
from app.grouping import exact_key, group_key
from app.models import Invoice, LineItem


def main(path: str) -> None:
    Base.metadata.create_all(bind=engine)
    with open(path) as f:
        data = json.load(f)

    db = SessionLocal()
    invoices: dict[tuple, Invoice] = {}
    count = 0
    try:
        for group in data.get("groups", []):
            for item in group.get("items", []):
                key = (
                    item.get("source"),
                    item.get("invoice"),
                    item.get("chassis"),
                )
                inv = invoices.get(key)
                if inv is None:
                    inv = Invoice(
                        source_file=item.get("source") or "unknown",
                        invoice_no=item.get("invoice"),
                        invoice_date=item.get("date"),
                        vehicle=item.get("vehicle"),
                        chassis=item.get("chassis"),
                    )
                    db.add(inv)
                    db.flush()
                    invoices[key] = inv
                desc = item["description"]
                part_no = item.get("partNo")
                db.add(
                    LineItem(
                        invoice_id=inv.id,
                        description=desc,
                        part_no=None if part_no in (None, "N/A") else part_no,
                        price=item["price"],
                        group_key=group_key(desc),
                        exact_key=exact_key(desc),
                    )
                )
                count += 1
        db.commit()
        print(f"Imported {count} line items across {len(invoices)} invoices.")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
