# Benchmark

## 1. Purpose

This benchmark reports the current document-processing coverage of the CompanyLens project. It measures PDF text-extraction outcomes, not the accuracy or completeness of workforce analysis.

## 2. Current Results

| Metric | Result |
|---|---:|
| Companies in registry | 100 |
| Document records processed | 295 |
| Successful extractions | 258 |
| Failed extractions | 37 |
| Extraction success rate | 87.5% |

The success rate is calculated as successful extractions divided by total document records: 258 / 295 × 100, rounded to one decimal place.

## 3. Interpretation

- A successful extraction means text was extracted from the PDF; it does not guarantee that every page or relevant detail was extracted correctly.
- A failed extraction means the document was not successfully processed by the current pipeline.
- Company-level coverage means each registered company has at least one successfully extracted document. It does not mean every report or the latest report for each company was processed.
- These results measure document-processing coverage only. They do not measure the accuracy, completeness, or quality of evidence-based Q&A or workforce analysis.

## 4. Limitations

Results depend on the current document registry and processing run. Source availability, unsupported PDF structures, interrupted downloads, and extraction errors can affect the results.

The figures should not be interpreted as complete coverage of all company disclosures. Failed documents remain recorded so that processing gaps can be reviewed.