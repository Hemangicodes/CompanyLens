import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data" / "processed" / "evidence_digest.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "company_intelligence.json"

companies = defaultdict(lambda: defaultdict(list))

with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        company = row.get("company", "").strip()
        category = row.get("category", "").strip()

        if not company or not category:
            continue

        companies[company][category].append({
            "financial_year": row.get("financial_year", ""),
            "snippet": row.get("snippet", ""),
            "page": row.get("page", ""),
            "source_url": row.get("source_url", ""),
            "evidence_status": "candidate_not_verified"
        })

result = {
    "dataset_name": "CompanyLens",
    "dataset_type": "source-linked evidence",
    "source_file": "evidence_digest.csv",
    "company_count": len(companies),
    "verification_note": (
        "These are extracted evidence candidates, not independently "
        "verified company conclusions."
    ),
    "companies": [
        {
            "company": company,
            "categories": [
                {
                    "category": category,
                    "evidence_count": len(items),
                    "evidence": items
                }
                for category, items in sorted(category_data.items())
            ]
        }
        for company, category_data in sorted(companies.items())
    ]
}

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT_FILE.open("w", encoding="utf-8") as file:
    json.dump(result, file, ensure_ascii=False, indent=2)

print(f"Companies structured: {len(companies)}")
print(f"Evidence records structured: {sum(len(items) for data in companies.values() for items in data.values())}")
print(f"Saved: {OUTPUT_FILE.relative_to(ROOT)}")
