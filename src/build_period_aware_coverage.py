import csv
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "data" / "documents.csv"
OVERRIDES = ROOT / "data" / "processed" / "reporting_period_overrides.csv"
OUT_DETAIL = ROOT / "data" / "processed" / "period_aware_document_inventory.csv"
OUT_SUMMARY = ROOT / "data" / "processed" / "period_aware_company_coverage.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

documents = read_csv(DOCS)
overrides = read_csv(OVERRIDES)

override_by_file = {
    row["local_filename"]: row
    for row in overrides
    if row.get("local_filename")
}

detail = []

for doc in documents:
    filename = doc.get("local_filename", "")
    label = doc.get("financial_year", "")
    override = override_by_file.get(filename)

    row = {
        "company": doc.get("company", ""),
        "document_type": doc.get("document_type", ""),
        "original_label": label,
        "local_filename": filename,
        "source_url": doc.get("source_url", ""),
        "period_start": "",
        "period_end": "",
        "period_basis": "needs_review",
        "period_note": "Could not safely determine exact reporting period from label alone.",
    }

    if override:
        row["period_start"] = override.get("period_start", "")
        row["period_end"] = override.get("period_end", "")
        row["period_basis"] = override.get("period_basis", "verified_override")
        row["period_note"] = override.get("evidence", "Recorded reporting-period override.")
    else:
        # Standard Indian April–March FY labels, e.g. NSE-tag-2023-2024 or 2023-24.
        match = re.search(r"(?<!\d)(20\d{2})[-/](20\d{2}|\d{2})(?!\d)", label)
        if match:
            start_year = int(match.group(1))
            end_text = match.group(2)
            end_year = int(end_text) if len(end_text) == 4 else (start_year // 100) * 100 + int(end_text)

            if end_year == start_year + 1:
                row["period_start"] = f"{start_year}-04-01"
                row["period_end"] = f"{end_year}-03-31"
                row["period_basis"] = "standard_apr_mar_fy"
                row["period_note"] = "Interpreted from a consecutive-year financial-year label; not independently checked against report text."
            elif end_year == start_year:
                row["period_basis"] = "needs_review"
                row["period_note"] = "Same-year label; not assumed to be a calendar year without report evidence."
            else:
                row["period_basis"] = "needs_review"
                row["period_note"] = "Non-standard year range; requires report evidence."

    detail.append(row)

with OUT_DETAIL.open("w", encoding="utf-8-sig", newline="") as f:
    fields = list(detail[0].keys()) if detail else []
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(detail)

by_company = defaultdict(list)
for row in detail:
    if row["document_type"].strip().lower() == "annual_report":
        by_company[row["company"]].append(row)

summary = []
for company in sorted(by_company):
    rows = by_company[company]
    standard = sorted({
        f'{r["period_start"][:4]}-{r["period_end"][:4]}'
        for r in rows if r["period_basis"] == "standard_apr_mar_fy"
    })
    calendar = sorted({
        r["period_start"][:4]
        for r in rows if r["period_basis"] == "calendar_year" and r["period_start"]
    })
    extended = [
        f'{r["period_start"]} to {r["period_end"]}'
        for r in rows if r["period_basis"] == "extended_reporting_period"
    ]
    review_count = sum(r["period_basis"] == "needs_review" for r in rows)

    summary.append({
        "company": company,
        "annual_report_records": len(rows),
        "standard_apr_mar_fys": "; ".join(standard),
        "calendar_year_periods": "; ".join(calendar),
        "extended_periods": "; ".join(extended),
        "records_needing_review": review_count,
        "coverage_note": "Period classification only; does not establish that every required reporting period is present."
    })

with OUT_SUMMARY.open("w", encoding="utf-8-sig", newline="") as f:
    fields = list(summary[0].keys()) if summary else []
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(summary)

print(f"Documents classified: {len(detail)}")
print(f"Annual-report companies summarized: {len(summary)}")
print(f"Saved: {OUT_DETAIL.relative_to(ROOT)}")
print(f"Saved: {OUT_SUMMARY.relative_to(ROOT)}")
