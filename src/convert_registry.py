import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "ind_nifty100list.csv"
OUTPUT = ROOT / "data" / "companies.csv"

with SOURCE.open("r", encoding="utf-8-sig", newline="") as file:
    rows = csv.DictReader(file)
    companies = [
        {
            "company_name": row["Company Name"].strip(),
            "ticker": row["Symbol"].strip()
        }
        for row in rows
        if row.get("Company Name") and row.get("Symbol")
    ]

with OUTPUT.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["company_name", "ticker"])
    writer.writeheader()
    writer.writerows(companies)

print(f"Created {OUTPUT} with {len(companies)} companies.")