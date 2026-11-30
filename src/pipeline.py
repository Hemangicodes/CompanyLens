import csv
import json
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "documents.csv"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
METADATA_PATH = PROCESSED_DIR / "documents.json"


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with CSV_PATH.open("r", newline="", encoding="utf-8-sig") as file:
        documents = list(csv.DictReader(file))

    records = []

    for document in documents:
        pdf_path = RAW_DIR / document["local_filename"]

        if not pdf_path.exists():
            print(f"Missing PDF: {pdf_path}")
            status = "missing_file"
            page_count = 0
            text = ""
        else:
            reader = PdfReader(str(pdf_path))
            page_text = []

            for page_number, page in enumerate(reader.pages, start=1):
                extracted = page.extract_text() or ""
                page_text.append(f"\n--- Page {page_number} ---\n{extracted}")

            text = "\n".join(page_text)
            page_count = len(reader.pages)
            text_path = PROCESSED_DIR / f"{pdf_path.stem}.txt"
            text_path.write_text(text, encoding="utf-8")
            status = "success" if text.strip() else "empty"

            print(f"{document['company']}: {page_count} pages; {len(text)} characters")

        records.append({
            "company": document["company"],
            "document_type": document["document_type"],
            "source_url": document["source_url"],
            "filename": document["local_filename"],
            "page_count": page_count,
            "extraction_status": status
        })

    METADATA_PATH.write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )

    print(f"Metadata saved to: {METADATA_PATH}")


if __name__ == "__main__":
    main()