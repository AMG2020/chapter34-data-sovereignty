# From Data Ownership to Data Sovereignty in Digital Agriculture

Public reproducibility materials for Chapter 34. **Working audit release, 16 December 2026; not a completed review or final eligible corpus.** The chapter title is unchanged.

## What this release contains

- Dated protocol amendment A2, separating scoping review, bibliometric mapping and normative/legal synthesis.
- A register of 3,644 records from the 30 November Rayyan snapshot plus 10 unmatched PubMed update candidates. These 10 comprise nine additions to the earlier PubMed result set and one probable later version of a report already identified; they are not 10 verified new studies.
- All baseline screening votes and AI/lexical assessment methods preserved separately from final-review fields. No new final human adjudications have been recorded. No cloud Rayyan decisions were changed.
- A completed PubMed retrieval update through 16 December 2026: 297 identifiers and XML records reconciled exactly, with no query warnings. The preliminary rejected-phrase run is not the final query. Source update matching yielded 287 baseline links and 10 candidates requiring adjudication.
- Nine individually assessed update titles/abstracts: five proposals to advance to full text and four exclusion proposals. These are AI-assisted, not independent human decisions or final full-text inclusion.
- Independently retrieved public bibliographic metadata for 2,873 of the 3,654 current candidate records: 2,584 OpenAlex exact DOI/title matches and 289 PubMed matches. The other 781 candidates remain represented by stable IDs and available DOIs; their citation fields are intentionally unresolved rather than copied from controlled exports. This is not a claim that the public bibliography is finished.
- Bibliography exports in CSV, RIS and BibTeX; source queries/checksums; duplicate/retraction candidate logs; report-version linkage; extraction and claim-register schemas; and executable import, update and audit scripts.

The native Scopus pilot and 168-record shortlist are historical workflow products. Neither is the final eligible corpus. Their network counts must not be presented as final findings.

## Reproduce the audit

Python 3.10+ standard library is sufficient for the offline audit:

```sh
python scripts/audit_release.py
python scripts/audit_release.py --final
```

The first command should pass record-integrity checks and report incomplete closure. **The second command must currently exit nonzero.** It guards against claiming a finished release with unresolved selection, missing evidence extraction or absent human verification. A successful integrity check does not mean the review is complete.

For online retrieval, see script docstrings. `update_pubmed.py` supports Python HTTPS or curl using certificate verification. `fetch_open_metadata.py` batches exact DOI lookups against OpenAlex; any API key is supplied through the environment and never recorded in provenance. Metadata enrichment is not screening or a replacement discovery search.

`import_snapshot.py` rebuilds the baseline from controlled original inputs and refuses to overwrite existing screening work. `integrate_pubmed_update.py` validates the full PMID set and preserves distinct reports/versions. `build_public_metadata.py` creates public citation fields only from independent OpenAlex/PubMed matches; retain private source metadata separately before running it. New live Rayyan exports must be reconciled by stable identifier and author votes before any final register is frozen.

## Data and rights

OpenAlex metadata is CC0. PubMed supplies the bibliographic facts used here. Factual citation metadata and our own audit annotations do not grant rights to publisher articles, abstracts or other third-party content. Private reviewer emails/notes, credentials, full abstracts, publisher PDFs and native proprietary database exports are excluded. Identifier crosswalks, methods and export hashes preserve provenance. See `methods/data-dictionary.md`.

No manuscript or author declarations are published here as a final chapter. The attached Word file is preserved locally as the revision baseline. Native Scopus-dependent analyses will require authorised access to the controlled source export; an open reference audit is not identical to unrestricted reproduction of a subscription citation index. The final release must state precisely which analyses run entirely from public inputs.

## Closure before the final release

Reconcile a fresh Rayyan export; close final searches and duplicate/version checks; complete all screening and author verification; retrieve/read/chart included full texts; check substantive citations; verify final VOSviewer outputs; reconcile PRISMA-ScR counts; and rewrite the chapter around those findings. A report not obtained is recorded as not retrieved, never as read. The final paper must acknowledge any such coverage limitation.

The final manuscript will cite a tagged release and exact commit. This working release is not that final research release.

## Methods and metadata sources

- [PRISMA-ScR](https://www.prisma-statement.org/scoping)
- [OpenAlex metadata and CC0](https://openalex.org/transparency)
- [OpenAlex DOI filtering](https://help.openalex.org/api/filtering/)
- [Crossref metadata reuse](https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-metadata-license-information/)
- [VOSviewer documentation](https://www.vosviewer.com/documentation/Manual_VOSviewer_1.6.20.pdf)

