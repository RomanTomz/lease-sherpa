# Lease Sherpa TODO

This document tracks follow-up work identified after the `Harden DI, OCR fallback, legislation sourcing, and citation flows` merge.

## High priority

- [ ] Expand supported **document types** for real user workflows:
  - [ ] `title_register`
  - [ ] `building_insurance`
  - [ ] `service_charge_correspondence`
  - [ ] `other_document` fallback
- [ ] Update CLI `analyze --type` choices to match all model-level `DocumentType` values.
- [ ] Add a lightweight auto-classifier fallback when `--type` is missing/uncertain.

## Trust & legal sources

- [ ] Integrate GOV.UK leasehold guidance (`https://www.gov.uk/leasehold-property`) as a **guidance** source, not sole authority.
- [ ] Keep legislation answers grounded in **primary law** (`legislation.gov.uk`) with section-level citations.
- [ ] Add/upgrade tribunal and case outcome source integrations for dispute context.
- [ ] Surface citation source-tier labels in responses (`primary_law`, `guidance`, `tribunal_case`).

## Document ingestion UX

- [ ] Add upload guidance in docs:
  - [ ] Separate folders are optional.
  - [ ] Explicit per-document typing is currently required for best quality.
  - [ ] Recommend an `other docs` bucket until richer types are added.
- [ ] Add examples for multi-year service charge correspondence ingestion.

## OCR & extraction quality

- [ ] Add end-to-end OCR tests with scanned PDFs (when OCR deps are installed).
- [ ] Add extraction quality metrics by document type.
- [ ] Add explicit warning/reporting when OCR is disabled and scanned PDFs are detected.

## Testing & reliability

- [ ] Ensure CI installs runtime deps before test collection to avoid `ModuleNotFoundError` on `pydantic`.
- [ ] Add integration tests for the cited advisory flow:
  - [ ] `research_with_citations` -> `process_with_citations`
  - [ ] Document context retrieval path via RAG search
- [ ] Add regression tests for CLI type coverage vs model enum.

