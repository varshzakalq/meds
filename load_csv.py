"""
Load medicines from a CSV file into the database.

Expected CSV header row (exact names, from your export):
    Sr No,Drug Code,Generic Name,Unit Size,MRP,Group Name

"Sr No" is not stored -- our table uses its own auto-increment id.
"Drug Code" is treated as unique; rows with a Drug Code already in
the DB are skipped so re-running this script is safe.

Usage:
    python load_csv.py data/medicines.csv
"""

import csv
import sys
from app import app
from models import db, Medicine

# Map CSV header -> model field
COLUMN_MAP = {
    "Drug Code": "drug_code",
    "Generic Name": "generic_name",
    "Unit Size": "unit_size",
    "MRP": "mrp",
    "Group Name": "group_name",
}


def load_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:  # utf-8-sig strips a stray BOM if Excel added one
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("CSV is empty, nothing to do.")
        return

    missing_cols = [c for c in COLUMN_MAP if c not in reader.fieldnames]
    if missing_cols:
        print(f"CSV is missing expected column(s): {missing_cols}")
        print(f"Found columns: {reader.fieldnames}")
        return

    with app.app_context():
        existing_codes = {code for (code,) in db.session.query(Medicine.drug_code).all()}

        objects = []
        skipped = 0
        for row in rows:
            drug_code = row.get("Drug Code", "").strip()
            generic_name = row.get("Generic Name", "").strip()

            if not generic_name or not drug_code or drug_code in existing_codes:
                skipped += 1
                continue

            mrp_raw = row.get("MRP", "").strip()
            try:
                mrp = float(mrp_raw) if mrp_raw else None
            except ValueError:
                mrp = None  # non-numeric MRP value in the CSV, leave blank rather than crash

            objects.append(Medicine(
                drug_code=drug_code,
                generic_name=generic_name,
                unit_size=row.get("Unit Size", "").strip() or None,
                mrp=mrp,
                group_name=row.get("Group Name", "").strip() or None,
            ))
            existing_codes.add(drug_code)  # guard against dupes within the same CSV too

        if objects:
            db.session.bulk_save_objects(objects)
            db.session.commit()

        print(f"Inserted {len(objects)} rows, skipped {skipped} (empty/duplicate).")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python load_csv.py <path-to-csv>")
        sys.exit(1)
    load_csv(sys.argv[1])
