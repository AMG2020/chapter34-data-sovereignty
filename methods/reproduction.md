# Reproduce the release

Use Python 3.12 or a compatible interpreter and the packages listed in scripts/requirements.txt. Native VOSviewer 1.6.20 requires a compatible Java runtime. The raw Scopus export is not redistributed; obtain it lawfully using the query and export description in the historical archive. Compare its SHA-256 with analysis/vosviewer-clean/preprocessing.json before attempting exact input reproduction.

## Inspect and rebuild without a database subscription

1. Inspect manuscript/chapter34.md and the 70-source evidence and bibliography files.
2. Rebuild Word with `python scripts/build_chapter.py` (python-docx).
3. Rebuild the three diagrams with `python scripts/draw_framework_figures.py` and the network rendering with `python scripts/render_clean_landscape.py` (matplotlib). These use local saved graph coordinates and cluster assignments; no new layout is inferred.
4. Run `python scripts/audit_release.py` after regenerating checksums as described below. A rebuilt DOCX may differ in ZIP metadata; the supplied checksum verifies the supplied artifact, not universal byte-identical rebuilding.

The optional CH34_VENDOR environment variable lets a task-local package folder take precedence. It is not required in a normal environment. The scripts use Times New Roman when available, otherwise a serif fallback; installed fonts affect visual reproduction. SVG text remains editable and PDF fonts are embedded. PNGs are 400 dpi. Label sizes are designed to remain at least about 7 pt at 5.5 in width; the two portrait diagrams are authored at 5.5 in with 8 pt or larger labels.

## Rebuild the bibliographic network with lawful raw data

Run `python scripts/prepare_clean_vosviewer.py --scopus-csv PATH_TO_EXPORT.csv`. This applies the explicit 18-entry thesaurus to per-record unique author keywords, counts occurrences by document and retains terms with minimum occurrence 5. For a record containing m selected canonical terms, each unordered pair receives 1/(m-1) when m>1. The output is a graph for native VOSviewer import, not a claim of a fresh native bibliographicCSV import.

With VOSviewer 1.6.20, run the equivalent of:

```
java -jar VOSviewer.jar -map analysis/vosviewer-clean/input_map.txt -network analysis/vosviewer-clean/input_network.txt -run_layout -run_clustering -attraction 2 -repulsion 1 -resolution 1 -min_cluster_size 5 -merge_small_clusters true -save_map NEW_MAP.txt -save_network NEW_NETWORK.txt
```

Use new output filenames to avoid an overwrite dialog. The run_layout and run_clustering parameters are flags with no following true argument. The saved final graph has 395 nodes, 5,058 links and 12 clusters. Layout and partition can vary on a fresh optimization because no random seed is asserted. Reopen clean_map.txt and clean_network.txt to recover the supplied state exactly. The publication renderer retains all coordinates, cluster IDs and links, applies colour/shape distinctions, and repositions selected labels with leader lines.

The historical uncleaned 402-node map remains separate. Do not use its counts or cluster IDs as those of the current cleaned map. Cluster identifiers have no fixed thematic meaning.

## Academic-subset coverage diagnostic

Run `python scripts/check_selected_density.py --scopus-csv PATH_TO_EXPORT.csv` (networkx). The diagnostic restricts DOI matching to the 35 academic reports in the final register. It records 16 exact matches,15 keyword-bearing records, 7 nodes with minimum occurrence 2 and 9 links. These are not all 35 reports; missing and variant-version metadata are not treated as empty keyword lists. The manuscript selects the broad-map orientation option and does not publish an incomplete subset map as complete.

## Checksums and limits

SHA256SUMS.json covers every release file other than itself. Generate it only after final artifacts are saved, using sorted relative paths and SHA-256 of exact bytes. Then run the audit. Downloading a source through a public locator may yield a newer version than the reviewed one; use recorded version/date, reading unit and retrieval hash where available. A hash documents identity, not validity. Full texts and restricted raw records remain outside the public release.
