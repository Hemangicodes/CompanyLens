from pathlib import Path
import re

path = Path("data/processed/Annual-Report-FY-26.txt")
text = path.read_text(encoding="utf-8", errors="replace")

pages = re.split(r"--- Page (\d+) ---", text)
keywords = re.compile(
    r"revenue|turnover|profit|EBITDA|segment|capacity|order book|"
    r"cash flow|debt|risk|business overview|products",
    re.IGNORECASE
)

shown = 0
for i in range(1, len(pages), 2):
    page_number = pages[i]
    page_text = pages[i + 1]
    for match in keywords.finditer(page_text):
        start = max(0, match.start() - 120)
        end = min(len(page_text), match.end() + 220)
        snippet = " ".join(page_text[start:end].split())
        print(f"Page {page_number}: {snippet}")
        shown += 1
        if shown >= 20:
            break
    if shown >= 20:
        break

if shown == 0:
    print("No matching evidence keywords found in this text file.")
