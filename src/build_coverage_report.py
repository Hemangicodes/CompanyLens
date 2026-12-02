import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPANIES_FILE = ROOT / "data" / "companies.csv"
DOCUMENTS_FILE = ROOT / "data" / "documents.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "company_year_coverage.csv"
ISSUES_FILE = ROOT / "data" / "processed" / "coverage_year_label_issues.csv"

TARGET_YEARS = ["2023-24", "2024-25", "2025-26"]

def normalize_year(value):
    value = (value or "").strip()

    # Labels such as NSE-tag-2025-2026
    match = re.search(r"(\d{4})-(\d{4})$", value)
    if match:
        start, end = map(int, match.groups())
        if end == start + 1:
            return f"{start}-{str(end)[-2:]}", ""
        return "", "Unusual year range; needs review"

    # Labels such as 2025-26
    match = re.fullmatch(r"(\d{4})-(\d{2})", value)
    if match:
        start = int(match.group(1))
        end = int(match.group(2))
        if end == (start + 1) % 100:
            return f"{start}-{str(start + 1)[-2:]}", ""
        return "", "Unusual year label; needs review"

    # A bare year doesn't establish the financial year with certainty.
    if re.fullmatch(r"\d{4}", value):
        return "", "Bare year; financial year is ambiguous"

    return "", "Unrecognized year label"

with COMPANIES_FILE.open("r", encoding="utf-8-sig", newline="") as f:
    companies = list(csv.DictReader(f))

with DOCUMENTS_FILE.open("r", encoding="utf-8-sig", newline="") as f:
    documents = list(csv.DictReader(f))

counts = Counter()
issues = []

for row in documents:
    company = (row.get("company") or "").strip()
    doc_type = (row.get("document_type") or "").strip()
    year_label = (row.get("financial_year") or "").strip()

    normalized, issue = normalize_year(year_label)

    if issue:
        issues.append({
            "company": company,
            "document_type": doc_type,
            "financial_year_label": year_label,
            "local_filename": row.get("local_filename", ""),
            "source_url": row.get("source_url", ""),
            "issue": issue,
        })
    elif doc_type == "annual_report" and normalized:
        counts[(company, normalized)] += 1

coverage_rows = []

for company_row in companies:
    company = (company_row.get("company_name") or "").strip()
    output = {
        "company": company,
        "ticker": company_row.get("ticker", ""),
    }

    for year in TARGET_YEARS:
        output[f"FY_{year}_annual_report_records"] = counts[(company, year)]

    output["target_years_with_records"] = sum(
        counts[(company, year)] > 0 for year in TARGET_YEARS
    )
    output["target_years_missing"] = "; ".join(
        year for year in TARGET_YEARS if counts[(company, year)] == 0
    )
    coverage_rows.append(output)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_FILE.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=coverage_rows[0].keys())
    writer.writeheader()
    writer.writerows(coverage_rows)

with ISSUES_FILE.open("w", encoding="utf-8-sig", newline="") as f:
    fields = [
        "company", "document_type", "financial_year_label",
        "local_filename", "source_url", "issue"
    ]
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(issues)

print(f"Companies in coverage report: {len(coverage_rows)}")
print(f"Annual-report records with recognized target years: {sum(counts.values())}")
print(f"Records with year labels needing review: {len(issues)}")
print(f"Companies with all 3 target years: {sum(r['target_years_with_records'] == 3 for r in coverage_rows)}")
print(f"Saved: {OUTPUT_FILE.relative_to(ROOT)}")
print(f"Saved: {ISSUES_FILE.relative_to(ROOT)}")
