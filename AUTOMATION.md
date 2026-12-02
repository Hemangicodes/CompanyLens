
### `AUTOMATION.md`

```markdown
# Automation

## 1. Overview

CompanyLens automates parts of the annual-report collection and processing workflow. The scripts are run manually from the project folder; the workflow is not a continuously running scheduled service.

## 2. Automated Tasks

- **Report discovery:** `src/discover_filings.py` searches for annual-report links and saves discovered records to `data/discovered_annual_reports.csv`.
- **PDF processing:** `src/pipeline.py` reads document records, downloads available PDFs, and extracts text.
- **Repeat-run handling:** Existing valid local documents can be skipped, reducing unnecessary downloads and reprocessing.
- **Coverage reporting:** The processing workflow records outcomes in `data/processed/coverage.json`.
- **Evidence and company outputs:** Additional scripts in `src/` build or inspect evidence, coverage, and company-level reporting files.
- **Dashboard display:** `app/main.py` reads existing outputs and presents them through Streamlit. The application also supports evidence-based Q&A with the configured local Ollama model.

## 3. Tasks Requiring Manual Action

A person currently needs to:
- Run the discovery, processing, and required output-building scripts.
- Review failed downloads and text extractions.
- Check whether discovered reports match the intended company and reporting period.
- Review or update the document registry when needed.
- Verify important extracted information against the original PDF.
- Start the Streamlit application when the dashboard is needed.

## 4. Running the Workflow

Run commands from the project root in PowerShell. The discovery and processing scripts can be run with:

```powershell
python src/discover_filings.py
python src/pipeline.py