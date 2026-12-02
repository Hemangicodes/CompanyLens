import csv
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parent.parent
COMPANIES_CSV = ROOT / "data" / "companies.csv"
OUTPUT_CSV = ROOT / "data" / "discovered_annual_reports.csv"
ERRORS_CSV = ROOT / "data" / "discovery_errors.csv"

NSE_HOME = "https://www.nseindia.com"
NSE_API = "https://www.nseindia.com/api/annual-reports"

# Three most recently completed Indian financial years:
# FY 2023-24, FY 2024-25, FY 2025-26
MIN_TO_YEAR = 2024
MAX_TO_YEAR = 2026

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": NSE_HOME + "/",
}


def read_companies():
    with COMPANIES_CSV.open(
        "r", newline="", encoding="utf-8-sig"
    ) as file:
        return list(csv.DictReader(file))


def main():
    companies = read_companies()
    found = []
    errors = []

    session = requests.Session()
    session.headers.update(HEADERS)

    # NSE may require a website session before the API request.
    try:
        session.get(NSE_HOME, timeout=30)
    except requests.RequestException as error:
        print(f"Could not open NSE homepage: {error}")
        return

    for index, company_row in enumerate(companies, start=1):
        company = company_row.get("company_name", "").strip()
        symbol = company_row.get("ticker", "").strip()

        if not company or not symbol:
            errors.append({
                "company": company,
                "ticker": symbol,
                "error": "Missing company_name or ticker in companies.csv",
            })
            continue

        try:
            response = session.get(
                NSE_API,
                params={"index": "equities", "symbol": symbol},
                timeout=30,
            )
            response.raise_for_status()
            payload = response.json()
            reports = payload.get("data", [])

            for report in reports:
                from_year = str(report.get("fromYr", "")).strip()
                to_year = str(report.get("toYr", "")).strip()
                url = str(report.get("fileName", "")).strip()

                if not from_year.isdigit() or not to_year.isdigit():
                    continue

                if not MIN_TO_YEAR <= int(to_year) <= MAX_TO_YEAR:
                    continue

                if not url.startswith("http"):
                    continue

                filename = Path(urlparse(url).path).name
                if not filename:
                    continue

                found.append({
                    "company": company,
                    "document_type": "annual_report",
                    "financial_year": f"{from_year}-{to_year[-2:]}",
                    "source_url": url,
                    "local_filename": filename,
                    "source_from_year": from_year,
                    "source_to_year": to_year,
                })

            print(f"[{index}/{len(companies)}] {company}: found {len(reports)} record(s)")

        except Exception as error:
            errors.append({
                "company": company,
                "ticker": symbol,
                "error": str(error),
            })
            print(f"[{index}/{len(companies)}] {company}: discovery failed")

        # Be gentle with the source; avoid rapid repeated requests.
        time.sleep(1.2)

    columns = [
        "company",
        "document_type",
        "financial_year",
        "source_url",
        "local_filename",
        "source_from_year",
        "source_to_year",
    ]

    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(found)

    with ERRORS_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["company", "ticker", "error"]
        )
        writer.writeheader()
        writer.writerows(errors)

    print(f"\nDiscovery complete: {len(found)} report link(s) found.")
    print(f"Saved links to: {OUTPUT_CSV}")
    print(f"Saved errors to: {ERRORS_CSV}")


if __name__ == "__main__":
    main()