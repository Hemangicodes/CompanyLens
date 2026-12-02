import csv
from pathlib import Path

root = Path.cwd()
coverage_file = root / "data" / "processed" / "company_year_coverage.csv"
output_file = root / "data" / "processed" / "coverage_gaps.csv"

with coverage_file.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

gaps = []

for row in rows:
    for year in ["2023-24", "2024-25", "2025-26"]:
        column = f"FY_{year}_annual_report_records"
        if int(row.get(column, 0) or 0) == 0:
            gaps.append({
                "company": row["company"],
                "ticker": row["ticker"],
                "missing_financial_year": year
            })

with output_file.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["company", "ticker", "missing_financial_year"]
    )
    writer.writeheader()
    writer.writerows(gaps)

print(f"Missing company-year pairs: {len(gaps)}")
print(f"Companies with at least one gap: {len(set(r['company'] for r in gaps))}")
print("\nMissing years by company:")
for row in gaps:
    print(f"{row['company']} ({row['ticker']}): FY {row['missing_financial_year']}")

print(f"\nSaved: {output_file.relative_to(root)}")
