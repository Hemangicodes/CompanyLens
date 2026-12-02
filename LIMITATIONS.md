
### `LIMITATIONS.md`

```markdown
# CompanyLens - Known Limitations

## Current processing results

- 100 registered companies.
- 100 companies have at least one successfully extracted document.
- 295 document rows are recorded.
- 258 document extractions succeeded.
- 37 document extractions failed.
- The extraction success rate is approximately 87.5%.

Company-level coverage means that at least one document for each registered company was extracted. It does not mean that every report, or each company's latest annual report, was processed.

## Known issues

- Some source URLs return ZIP files rather than PDFs. The current pipeline expects PDFs and does not extract those ZIP files.
- Some PDFs contain malformed or unsupported structures that the current parser cannot read.
- Some PDF streams exceed parser limits or end unexpectedly.
- Large downloads may be interrupted by connection failures.
- A successful extraction does not guarantee that every page or relevant detail in a document was extracted correctly.
- Reporting periods and document types need verification before a report can be described as a company's latest annual report.
- Quarterly disclosures have not been confirmed as collected and processed.
- Evidence retrieval and local-model answers depend on the quality and coverage of the extracted text and prepared evidence. Answers should be checked against their source reports.

## Interpretation

The coverage figures describe the current registry and extraction run. They should not be interpreted as complete or verified coverage of all company disclosures. Failed documents remain recorded so that processing gaps are visible.

The Q&A feature is evidence-based assistance, not a guarantee of exhaustive discovery or independently verified workforce analysis.