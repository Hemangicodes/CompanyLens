import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "data" / "processed" / "period_aware_document_inventory.csv"
OUTPUT = ROOT / "data" / "processed" / "period_aware_coverage_gaps.csv"

targets = [
    ("2023-24", "2023-04-01", "2024-03-31"),
    ("2024-25", "2024-04-01", "2025-03-31"),
    ("2025-26", "2025-04-01", "2026-03-31"),
]

with INVENTORY.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

annual = [r for r in rows if r.get("document_type") == "annual_report"]
companies = sorted({r.get("company", "") for r in annual if r.get("company")})

gaps = []
for company in companies:
    company_rows = [r for r in annual if r.get("company") == company]

    for fy, start, end in targets:
        match = any(
            r.get("period_basis") == "standard_apr_mar_fy"
            and r.get("period_start") == start
            and r.get("period_end") == end
            for r in company_rows
        )

        if not match:
            other_periods = [
                f'{r.get("period_basis")}: {r.get("period_start")} to {r.get("period_end")}'
                for r in company_rows
                if r.get("period_basis") in ("calendar_year", "extended_reporting_period", "september_year_end")
            ]
            gaps.append({
                "company": company,
                "target_fy": fy,
                "status": "no_matching_standard_apr_mar_report_in_inventory",
                "other_nonstandard_periods": "; ".join(sorted(set(other_periods))),
                "note": "Inventory gap only; verify company fiscal calendar and source filings before concluding report is absent."
            })

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    fields = [
        "company", "target_fy", "status",
        "other_nonstandard_periods", "note"
    ]
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(gaps)

print(f"Gap records: {len(gaps)}")
print(f"Companies with at least one gap: {len(set(r['company'] for r in gaps))}")
print(f"Saved: {OUTPUT.relative_to(ROOT)}")

