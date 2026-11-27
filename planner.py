"""Calculate reorder quantities using one row per synthetic inventory item."""
import argparse
import csv
import sqlite3
import sys

FIELDS = ("sku", "on_hand", "daily_demand", "lead_days", "buffer")

def plan(rows):
    with sqlite3.connect(":memory:") as db:
        db.execute("""
            CREATE TABLE inventory (
                sku TEXT PRIMARY KEY, on_hand INTEGER, daily_demand INTEGER,
                lead_days INTEGER, buffer INTEGER
            )
        """)
        for line, row in enumerate(rows, 2):
            try:
                sku = row["sku"].strip()
                quantities = [int(row[field]) for field in FIELDS[1:]]
                if not sku or any(value < 0 or value > 1_000_000 for value in quantities):
                    raise ValueError
                db.execute("INSERT INTO inventory VALUES (?, ?, ?, ?, ?)", (sku, *quantities))
            except (ValueError, AttributeError, TypeError, KeyError) as exc:
                raise ValueError(f"row {line}: expected a SKU and integers from 0 to 1,000,000") from exc
            except sqlite3.IntegrityError as exc:
                raise ValueError(f"row {line}: duplicate SKU {sku}") from exc
        return db.execute("""
            WITH thresholds AS (
                SELECT sku, on_hand, daily_demand * lead_days + buffer AS reorder_point
                FROM inventory
            )
            SELECT sku, reorder_point, MAX(0, reorder_point - on_hand)
            FROM thresholds ORDER BY sku
        """).fetchall()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8", newline="") as source:
            rows = csv.DictReader(source)
            if tuple(rows.fieldnames or ()) != FIELDS:
                raise ValueError(f"expected header: {','.join(FIELDS)}")
            result = plan(rows)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"{exc}\n")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("sku", "reorder_point", "order_units"))
    writer.writerows(result)

if __name__ == "__main__":
    main()
