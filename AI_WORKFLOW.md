# AI Workflow

## 1. Current Workflow

CompanyLens collects annual-report documents, extracts their text, prepares structured evidence, and displays results in a Streamlit dashboard.

The project also includes local Ollama-powered question answering over retrieved report evidence. This is evidence-based Q&A; it is not the same as a fully automated workforce-analysis system.

## 2. Data Flow

1. Read the company registry from `data/companies.csv`.
2. Discover annual-report links using `src/discover_filings.py`.
3. Save discovered report metadata in `data/discovered_annual_reports.csv`.
4. Maintain selected document records in `data/documents.csv`.
5. Download available PDFs and extract their text using `src/pipeline.py`.
6. Save extracted text and processing reports under `data/processed/`.
7. Build and review evidence and company-level reporting outputs using the scripts in `src/`.
8. Display coverage and available company evidence through the Streamlit dashboard in `app/main.py`.
9. For supported questions, retrieve relevant evidence and use the configured local Ollama model to generate an answer.

## 3. AI-Assisted Question Answering

The current application supports local-model Q&A using retrieved report evidence. Answers depend on the quality and relevance of the extracted text and retrieved evidence.

The Q&A feature should not be treated as a guarantee that every workforce-related disclosure has been found or correctly interpreted. If evidence is missing or insufficient, the application should communicate that limitation rather than present an unsupported fact.

Automated, comprehensive workforce classification and verified workforce-trend analysis remain outside the confirmed scope of the current implementation.

## 4. Evidence Review and Reliability

PDF extraction and AI-assisted interpretation can both introduce errors. Extracted text may be missing, duplicated, or incorrectly ordered, and a model may misinterpret a disclosure.

Before relying on a finding:
- Verify it against the original report.
- Confirm the report's actual reporting period.
- Keep extracted facts separate from estimates or interpretations.
- Treat unavailable or unclear information as unknown rather than guessing.
- Use source references shown by the application to locate supporting evidence.

## 5. Current Limitations

CompanyLens provides report discovery, PDF text extraction, coverage reporting, evidence-based Q&A, and related company-level outputs. Its results depend on the documents collected, extraction quality, evidence retrieval, and local model behavior.

It does not establish complete coverage of all company disclosures or guarantee verified workforce insights for every company and reporting period.