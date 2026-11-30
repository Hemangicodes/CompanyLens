import csv
import json
from pathlib import Path

import requests
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "documents.csv"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
METADATA_PATH = PROCESSED_DIR / "documents.json"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with CSV_PATH.open("r", newline="", encoding="utf-8-sig") as file:
        documents = list(csv.DictReader(file))

    records = []

    for document in documents:
        company = document["company"].strip()
        filename = document["local_filename"].strip()
        url = document["source_url"].strip()
        pdf_path = RAW_DIR / filename

        download_status = "already_local"

        if not pdf_path.exists():
            try:
                print(f"Downloading: {company}")
                response = requests.get(url, timeout=60)
                response.raise_for_status()

                if not response.content.startswith(b"%PDF"):
                    raise ValueError("URL did not return a PDF")

                pdf_path.write_bytes(response.content)
                download_status = "downloaded"

            except Exception as error:
                print(f"Download failed for {company}: {error}")
                records.append({
                    "company": company,
                    "document_type": document["document_type"],
                    "source_url": url,
                    "filename": filename,
                    "download_status": "failed",
                    "extraction_status": "not_processed",
                    "error": str(error)
                })
                continue

        try:
            reader = PdfReader(str(pdf_path))
            page_text = []

            for page_number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                page_text.append(f"\n--- Page {page_number} ---\n{text}")

            extracted = "\n".join(page_text)
            text_path = PROCESSED_DIR / f"{pdf_path.stem}.txt"
            text_path.write_text(extracted, encoding="utf-8")

            extraction_status = "success" if extracted.strip() else "empty"
            error_message = ""

            print(f"{company}: {len(reader.pages)} pages; {extraction_status}")

        except Exception as error:
            extraction_status = "failed"
            error_message = str(error)
            print(f"Extraction failed for {company}: {error}")

        records.append({
            "company": company,
            "document_type": document["document_type"],
            "source_url": url,
            "filename": filename,
            "download_status": download_status,
            "extraction_status": extraction_status,
            "error": error_message
        })

    METADATA_PATH.write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )

    print(f"Report saved to: {METADATA_PATH}")


if __name__ == "__main__":
    main()