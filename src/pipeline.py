import csv
import json
from pathlib import Path

import requests
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
COMPANIES_CSV = ROOT / "data" / "companies.csv"
DOCUMENTS_CSV = ROOT / "data" / "documents.csv"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_PATH = PROCESSED_DIR / "coverage.json"


def read_csv(path):
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    companies = read_csv(COMPANIES_CSV)
    documents = read_csv(DOCUMENTS_CSV)

    registered = {
        row["company_name"].strip().casefold()
        for row in companies
        if row.get("company_name")
    }

    results = []
    processed_companies = set()

    for doc in documents:
        company = doc.get("company", "").strip()
        filename = doc.get("local_filename", "").strip()
        url = doc.get("source_url", "").strip()

        result = {
            "company": company,
            "filename": filename,
            "source_url": url,
            "download_status": "not_started",
            "extraction_status": "not_started",
            "page_count": 0,
            "error": ""
        }

        if company.casefold() not in registered:
            result["error"] = "Company is not listed in companies.csv"
            results.append(result)
            print(f"Skipped: {company} is not in the registry")
            continue

        if not filename:
            result["error"] = "Missing local_filename in documents.csv"
            results.append(result)
            continue

        pdf_path = RAW_DIR / filename
        text_path = PROCESSED_DIR / f"{pdf_path.stem}.txt"

        if (pdf_path.exists() and text_path.exists() and text_path.stat().st_size > 0 and "--- Page 1 ---" in text_path.read_text(encoding="utf-8", errors="replace" )):
            try:
                reader = PdfReader(str(pdf_path))
                result["download_status"] = "already_local"
                result["extraction_status"] = "success"
                result["page_count"] = len(reader.pages)
                processed_companies.add(company.casefold())
                print(f"{company}: already extracted — skipped")
                results.append(result)
                continue
            except Exception:
                pass
        try:
            if not pdf_path.exists():
                temp_path = pdf_path.with_suffix(pdf_path.suffix + ".part")
                last_error = None

                for attempt in range(1, 4):
                    try:
                        with requests.get(
                            url,
                            stream=True,
                            timeout=(20, 180),
                            headers={"User-Agent": "Mozilla/5.0"}
                        ) as response:
                            response.raise_for_status()

                            with open(temp_path, "wb") as file:
                                for chunk in response.iter_content(chunk_size=1024 * 1024):
                                    if chunk:
                                        file.write(chunk)

                        with open(temp_path, "rb") as file:
                            if file.read(4) != b"%PDF":
                                raise ValueError("URL did not return a valid PDF")

                        temp_path.replace(pdf_path)
                        result["download_status"] = "downloaded"
                        last_error = None
                        break

                    except Exception as error:
                        last_error = error
                        if temp_path.exists():
                            temp_path.unlink()

                        print(
                            f"{company}: download attempt {attempt}/3 failed — {error}"
                        )

                if last_error is not None:
                    raise last_error

            else:
                result["download_status"] = "already_local"

            reader = PdfReader(str(pdf_path))
            pages = []

            for number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                pages.append(f"\n--- Page {number} ---\n{text}")

            extracted = "\n".join(pages)
            text_path = PROCESSED_DIR / f"{pdf_path.stem}.txt"
            text_path.write_text(extracted, encoding="utf-8")

            result["page_count"] = len(reader.pages)
            result["extraction_status"] = (
                "success" if extracted.strip() else "empty"
            )
            processed_companies.add(company.casefold())
            print(f"{company}: {result['extraction_status']}")

        except Exception as error:
            result["download_status"] = (
                "failed" if not pdf_path.exists() else result["download_status"]
            )
            result["extraction_status"] = "failed"
            result["error"] = str(error)
            print(f"{company}: failed — {error}")

        results.append(result)

    report = {
        "registered_company_count": len(registered),
        "companies_with_extracted_documents": len(processed_companies),
        "document_count": len(documents),
        "documents": results
    }

    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Coverage report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()