import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
DOCUMENTS_CSV = ROOT / "data" / "documents.csv"
OUTPUT = PROCESSED_DIR / "evidence_candidates.csv"

MAX_PER_REPORT = 12
MAX_SNIPPET_CHARS = 650

# More specific phrases score higher than broad terms like "risk" or "segment".
KEYWORDS = [
    ("revenue from operations", 10),
    ("profit after tax", 10),
    ("loss after tax", 10),
    ("operating profit", 9),
    ("cash flow", 9),
    ("capital expenditure", 9),
    ("order book", 9),
    ("EBITDA", 8),
    ("net profit", 8),
    ("revenue", 7),
    ("turnover", 7),
    ("debt", 6),
    ("capacity", 6),
    ("guidance", 6),
    ("acquisition", 5),
    ("demerger", 5),
    ("business overview", 5),
    ("products", 4),
    ("risk", 3),
    ("segment", 3),
]

def clean(text):
    return " ".join(text.split())

# Map extracted text filenames to the matching document metadata.
metadata = {}
with DOCUMENTS_CSV.open("r", newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        local_name = row.get("local_filename", "").strip()
        if not local_name:
            continue
        stem = Path(local_name).stem
        metadata[stem.casefold()] = row

rows = []

for text_path in PROCESSED_DIR.glob("*.txt"):
    doc = metadata.get(text_path.stem.casefold(), {})
    text = text_path.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"--- Page (\d+) ---", text)

    candidates = []
    seen = set()

    for i in range(1, len(parts), 2):
        page_number = parts[i]
        page_text = parts[i + 1]

        for keyword, score in KEYWORDS:
            for match in re.finditer(re.escape(keyword), page_text, re.IGNORECASE):
                start = max(0, match.start() - 220)
                end = min(len(page_text), match.end() + 380)
                snippet = clean(page_text[start:end])

                if len(snippet) > MAX_SNIPPET_CHARS:
                    snippet = snippet[:MAX_SNIPPET_CHARS].rsplit(" ", 1)[0]

                key = (page_number, snippet.casefold())
                if key in seen:
                    continue
                seen.add(key)

                candidates.append({
                    "company": doc.get("company", ""),
                    "financial_year": doc.get("financial_year", ""),
                    "document_type": doc.get("document_type", ""),
                    "source_file": text_path.name,
                    "source_url": doc.get("source_url", ""),
                    "page": page_number,
                    "matched_keyword": match.group(0),
                    "evidence_snippet": snippet,
                    "verification_status": "candidate_not_verified",
                    "_score": score,
                })

    # Keep a balanced mix of evidence categories for this report.
    candidates.sort(key=lambda row: row["_score"], reverse=True)

    def category_for(keyword):
        keyword = keyword.casefold()

        if any(term in keyword for term in [
            "revenue", "profit", "loss", "ebitda", "turnover"
        ]):
            return "financial_performance"

        if any(term in keyword for term in [
            "cash flow", "capital expenditure", "debt"
        ]):
            return "cash_and_capital"

        if any(term in keyword for term in [
            "order book", "guidance", "acquisition", "demerger"
        ]):
            return "strategy_and_outlook"

        if any(term in keyword for term in [
            "capacity", "products", "business overview", "segment"
        ]):
            return "operations"

        return "risk_and_other"

    category_limits = {
        "financial_performance": 3,
        "cash_and_capital": 3,
        "strategy_and_outlook": 3,
        "operations": 3,
        "risk_and_other": 2,
    }

    selected = []
    category_counts = {}

    for candidate in candidates:
        category = category_for(candidate["matched_keyword"])
        if category_counts.get(category, 0) >= category_limits[category]:
            continue

        candidate["category"] = category
        selected.append(candidate)
        category_counts[category] = category_counts.get(category, 0) + 1

        if len(selected) >= MAX_PER_REPORT:
            break

    rows.extend(selected)

fieldnames = [
    "company", "financial_year", "document_type",
    "source_file", "source_url", "page", "matched_keyword",
    "category", "evidence_snippet", "verification_status"
]

with OUTPUT.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        row.pop("_score", None)
        writer.writerow(row)

print(f"Saved {len(rows)} bounded evidence candidates to {OUTPUT}")
print(f"Limit: {MAX_PER_REPORT} per text file")
