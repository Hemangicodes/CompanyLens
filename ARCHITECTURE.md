# CompanyLens - System Architecture

## Overview

CompanyLens is a company-disclosure processing project. It maintains a company registry, discovers annual-report links, downloads available documents, extracts PDF text, prepares coverage and evidence outputs, and presents results through a Streamlit dashboard.

The application also supports local Ollama-powered question answering over retrieved evidence.

## Main Components

### 1. Company registry

`data/companies.csv` contains the registered company list and ticker symbols. It is used as the reference list for company-level coverage.

### 2. Filing discovery

`src/discover_filings.py` discovers annual-report links and writes results to:

- `data/discovered_annual_reports.csv`
- `data/discovery_errors.csv`

### 3. Document registry

`data/documents.csv` stores document metadata, including company, document type, reporting-period label, source URL, and local filename.

### 4. Download and extraction pipeline

`src/pipeline.py` processes the document registry. It downloads available PDFs, extracts their text, and records download and extraction statuses. Existing extracted documents can be skipped to avoid unnecessary reprocessing.

### 5. Evidence and reporting outputs

Scripts in `src/` build or inspect coverage, evidence, and company-level outputs. Generated files are stored under `data/processed/`, including coverage reports, evidence files, and company intelligence outputs.

These outputs describe the collected and processed records. Their presence does not guarantee complete company-disclosure coverage or that every extracted fact has been verified against its source PDF.

### 6. Dashboard and Q&A

`app/main.py` provides the Streamlit interface. It displays coverage and available company information and supports evidence-based question answering using the configured local Ollama model.

The dashboard uses existing data outputs; running the dashboard does not itself perform the full discovery, download, and extraction workflow.

## Data Flow

```text
Company registry
       |
       v
Filing discovery
       |
       v
Document registry
       |
       v
PDF download and text extraction
       |
       +------> Raw documents
       |
       +------> Extracted text
                    |
                    v
          Evidence and reporting outputs
                    |
                    v
          Streamlit dashboard and Q&A