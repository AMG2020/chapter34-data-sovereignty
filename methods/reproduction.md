# Reproduction

Use Python 3.10 or later. The integrity audit uses the standard library only:

```sh
python scripts/audit_release.py
```

For the Word manuscript, install python-docx (build environment: version recorded in requirements.txt):

```sh
python -m pip install -r requirements.txt
python scripts/build_chapter.py
```

The builder reads manuscript/chapter34.md and writes manuscript/chapter34.docx with native Word headings and tables. The supplied DOCX was rendered with the bundled LibreOffice renderer and every page inspected. Layout may differ with other fonts or Word versions.

Open references/final-bibliography.ris in Zotero or import final-bibliography.bib. Follow public_full_text_or_instrument to obtain source texts. Legal instruments have specified reading units; downloads are not evidence of reading. Copyrighted reports are linked, not republished. Check SHA256SUMS.json for public-file integrity. The archive has its own historical manifests; only the root manifest describes this release.

The separate VOSviewer map uses the historical 3,454-record unscreened Scopus search export, not the 28-source purposive bibliography. See methods/vosviewer.md to reopen its saved state and reproduce the figure. No claim of identical fresh optimisation or completed eligibility screening is made.
