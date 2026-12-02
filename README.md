# CompanyLens

CompanyLens is a company-disclosure processing project. It collects annual-report PDFs, extracts their text, prepares coverage and evidence outputs, and presents results through a Streamlit dashboard. It also supports local Ollama-powered question answering over retrieved report evidence.

## Current Coverage

- Registered companies: 100
- Companies with at least one successfully extracted document: 100
- Document rows recorded: 295
- Successful extractions: 258
- Failed extractions: 37
- Extraction success rate: approximately 87.5%

**Coverage note:** These figures describe the current document registry and extraction run. They do not mean that every company’s latest annual report has been verified or processed. Successful extraction also does not guarantee that every page or relevant detail was extracted correctly.

## Features

- Annual-report link discovery
- PDF downloading and text extraction
- Document-processing coverage and failure reporting
- Prepared evidence and company-level reporting outputs
- Streamlit dashboard for viewing available results
- Evidence-based question answering using a configured local Ollama model

The Q&A feature depends on the collected documents, extracted text, retrieved evidence, and model behavior. Answers should be checked against the original report.

## Project Structure

```text
CompanyLens/
├── app/
│   └── main.py
├── data/
│   ├── companies.csv
│   ├── documents.csv
│   ├── discovered_annual_reports.csv
│   ├── raw/
│   └── processed/
│       ├── coverage.json
│       ├── failed_documents.csv
│       ├── evidence_digest.csv
│       └── company_intelligence.json
├── src/
│   ├── discover_filings.py
│   ├── pipeline.py
│   └── other processing and reporting scripts
├── AI_WORKFLOW.md
├── ARCHITECTURE.md
├── AUTOMATION.md
├── BENCHMARK.md
├── LIMITATIONS.md
├── README.md
└── requirements.txt