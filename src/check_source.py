import csv
from pathlib import Path

target = "Annual-Report-FY-26"

with open("data/documents.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        filename = row.get("local_filename", "").strip()
        if Path(filename).stem.casefold() == target.casefold():
            print("Matched filename:", repr(filename))
            print("Matched URL:", repr(row.get("source_url")))
