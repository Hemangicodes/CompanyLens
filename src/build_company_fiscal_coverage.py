import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "data" / "processed" / "period_aware_document_inventory.csv"
OUTPUT = ROOT / "data" / "processed" / "company_fiscal_coverage.csv"

with INVENTORY.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

annual = [r for r in rows if r.get("document_type") == "annual_report"]
companies = sorted({r.get("company", "") for r in annual if r.get("company")})

targets = {
    "standard_apr_mar_fy": [
        ("2023-24", "2023-04-01", "2024-03-31"),
        ("2024-25", "2024-04-01", "2025-03-31"),
        ("2025-26", "2025-04-01", "2026-03-31"),
    ],
    "calendar_year": [
        ("2023", "2023-01-01", "2023-12-31"),
        ("2024", "2024-01-01", "2024-12-31"),
        ("2025", "2025-01-01", "2025-12-31"),
    ],
    "september_year_end": [
        ("2023-24", "2023-10-01", "2024-09-30"),
        ("2024-25", "2024-10-01", "2025-09-30"),
        ("2025-26", "2025-10-01", "2026-09-30"),
    ],
}

output = []
for company in companies:
    docs = [r for r in annual if r.get("company") == company]
    bases = {r.get("period_basis", "") for r in docs}

    if "calendar_year" in bases:
        basis = "calendar_year"
    elif "september_year_end" in bases:
        basis = "september_year_end"
    elif "standard_apr_mar_fy" in bases:
        basis = "standard_apr_mar_fy"
    elif "extended_reporting_period" in bases:
        basis = "extended_only"
    else:
        basis = "needs_review"

    record = {"company": company, "fiscal_basis": basis}

    if basis in targets:
        for i, (label, start, end) in enumerate(targets[basis], start=1):
            present = any(
                r.get("period_start") == start and r.get("period_end") == end
                for r in docs
            )
            record[f"period_{i}_label"] = label
            record[f"period_{i}_status"] = "present" if present else "missing"
    else:
        for i in range(1, 4):
            record[f"period_{i}_label"] = "not_assessed"
            record[f"period_{i}_status"] = "not_comparable"

    output.append(record)

fields = [
    "company", "fiscal_basis",
    "period_1_label", "period_1_status",
    "period_2_label", "period_2_status",
    "period_3_label", "period_3_status",
]

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output)

print(f"Companies assessed: {len(output)}")
print("Fiscal basis counts:")
for basis, count in sorted(Counter(r["fiscal_basis"] for r in output).items()):
    print(f"  {basis}: {count}")

print(f"Saved: {OUTPUT.relative_to(ROOT)}")
