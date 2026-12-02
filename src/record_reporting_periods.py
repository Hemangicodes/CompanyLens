import csv
from pathlib import Path

root = Path.cwd()
output = root / "data" / "processed" / "reporting_period_overrides.csv"

records = [
    {
        "company": "ABB India Ltd.",
        "local_filename": "AR_26416_ABB_2024_2024_A_09042025195714.pdf",
        "original_label": "2024",
        "period_start": "2024-01-01",
        "period_end": "2024-12-31",
        "period_basis": "calendar_year",
        "evidence": "Extracted report page 1: financial year ended December 31, 2024."
    },
    {
        "company": "ABB India Ltd.",
        "local_filename": "AR_29243_ABB_2025_2025_A_14842087_09042026183132.pdf",
        "original_label": "2025",
        "period_start": "2025-01-01",
        "period_end": "2025-12-31",
        "period_basis": "calendar_year",
        "evidence": "Extracted report page 1: financial year ended December 31, 2025."
    },
    {
        "company": "Siemens Ltd.",
        "local_filename": "AR_29759_SIEMENS_2024_2026_A_21354062_13072026172733.pdf",
        "original_label": "NSE-tag-2024-2026",
        "period_start": "2024-10-01",
        "period_end": "2026-03-31",
        "period_basis": "extended_reporting_period",
        "evidence": "Extracted report page 1: October 1, 2024 to March 31, 2026."
    },
    {
        "company": "Varun Beverages Ltd.",
        "local_filename": "AR_29236_VBL_2025_2025_A_12339974_09032026143558.pdf",
        "original_label": "NSE-tag-2025-2025",
        "period_start": "2025-01-01",
        "period_end": "2025-12-31",
        "period_basis": "calendar_year",
        "evidence": "Extracted report page 1: financial year ended December 31, 2025."
    },
    {
        "company": "Varun Beverages Ltd.",
        "local_filename": "AR_26843_VBL_2024_2024_A_11072025110451.pdf",
        "original_label": "NSE-tag-2024-2024",
        "period_start": "2024-01-01",
        "period_end": "2024-12-31",
        "period_basis": "calendar_year",
        "evidence": "Extracted report page 1: financial year ended December 31, 2024."
    },
]

fields = [
    "company", "local_filename", "original_label",
    "period_start", "period_end", "period_basis", "evidence"
]

with output.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print(f"Confirmed reporting periods recorded: {len(records)}")
print(f"Saved: {output.relative_to(root)}")
