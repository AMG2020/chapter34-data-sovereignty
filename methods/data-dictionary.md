# Data dictionary

`CH34-000001` identifiers are stable within the 30 November snapshot. They identify records, not independently verified studies. New records receive new identifiers; do not renumber this baseline.

- `references/reference-register.csv`: bibliographic metadata only. `source_id` preserves source provenance; `doi` is normalised syntactically, not necessarily independently resolved. `public_locator` prefers DOI, then PubMed, then the supplied database landing page. A locator is not a guarantee of open full text.
- `references/all-candidates.ris` and `all-candidates.bib`: citation-manager equivalents without abstracts or private screening notes. All are candidates, not included studies.
- `references/chapter-citations.csv`: the attached manuscript's 21 bibliographic entries. Membership is not full-text verification.
- `screening/screening-register.csv`: prior Rayyan vote, prior local proposal, prior method and new final-review fields are separate. An empty final field means no final adjudication has been recorded. `native_type` comes from a verified matched original Scopus row when available. RIS `GEN` does not by itself establish report type.
- `screening/duplicate-candidates.csv`: equal normalised DOIs within the active snapshot; these are candidates requiring comparison, not deleted reports.
- `screening/retraction-flags.csv`: native type or title signal, requiring source verification. A notice and the underlying retracted article are different reports.
- `evidence/extraction.csv`: one row per included report when populated. Required evidence location refers to a source section/page/table; no fabricated page numbers.
- `evidence/claim-register.csv`: links each manuscript claim to evidence and distinguishes empirical/legal/normative support.
- `analysis/status.json`: baseline facts and explicit closure gates. `final_searches_closed`, `fresh_rayyan_reconciled` and `human_screening_verified` must reflect recorded evidence, never inferred approval.

Screening states at title/abstract: `advance`, `exclude`. Full-text outcomes: `include`, `exclude`, `not_retrieved`, `not_applicable`. A title/abstract exclusion requires a criterion-specific reason. `not_applicable` is permitted only after a title/abstract exclusion. Final inclusion requires the report to have been read and extraction completed. Reviewer fields use author-approved public names or aliases; contact details remain private.

Exclusion reasons: `E01_outside_date`; `E02_nonagricultural`; `E03_no_substantive_data_governance`; `E04_ineligible_report_type`; `E05_duplicate_report`; `E06_retracted_evidence`. A reason is only assigned when the corresponding evidence has been assessed. Lack of an abstract is not a reason. Not retrieved is a retrieval outcome, not an eligibility reason.

Publisher abstracts, full PDFs, private Rayyan notes and reviewer email addresses are intentionally absent. Basic bibliographic facts and author-generated methods/annotations are public; no ownership is asserted over third-party works.
