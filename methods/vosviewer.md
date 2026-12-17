# Bounded exploratory VOSviewer analysis

This is the saved historical VOSviewer 1.6.20 analysis of a broad, unscreened Scopus retrieval, not an eligibility-screened review corpus. It is separate from the 28-source critical review. See analysis/vosviewer/scopus_search_log.json for the exact query, retrieval date and database; pilot_settings.json records observed settings and limitations. The raw database export is not redistributed. Its SHA-256 is 9522a9f06634b5dca9199a75e3b476567280e7611fea9613ec6660605a607cbc. This limits independent reconstruction from raw records without lawful access; the saved map and figure remain independently inspectable.

## Reopen in VOSviewer

1. Download pilot_author_keywords_map.txt and pilot_author_keywords_network.txt from analysis/vosviewer to the same local folder.
2. Open VOSviewer, select Open, and supply the map file and network file in their corresponding fields. These are saved-map files, not Scopus CSV imports.
3. Select Network Visualization. Occurrences is the size weight. Inspect all labels interactively or use the supplied figure.

The saved state has 402 nodes, 5,366 links, 11 clusters and one connected component. Author-keyword co-occurrence used fractional counting, minimum five occurrences, all qualifying keywords selected, no thesaurus. Coordinates and cluster IDs are original exports. Colour palettes and visible labels may differ across interfaces without changing the graph. The printed figure uses a documented display palette keyed to these original cluster IDs.

The source has 3,454 records, 2,814 with author keywords. Native import may deduplicate; an exact native retained-document count was not captured. VOSviewer reported 8,328 keyword labels; an independent casefolded parser found 8,323. The difference is unresolved. The latter parser yields 5,368 links and is not substituted for the native 5,366-link graph. Advanced layout/clustering settings and random seeds were not fully preserved. Reopening the saved coordinates reproduces the saved state; identical fresh optimisation cannot be claimed.

## Re-render and audit

Install requirements.txt, then run `python scripts/render_vosviewer.py` and `python scripts/audit_release.py`. The renderer uses native coordinates and all native nodes and links, scales node area by occurrence weight, and places selected labels without changing node positions. It writes the PNG for the chapter. Label placement and colours are display choices. Cluster assignments have not been substantively validated; co-occurrence cannot establish eligibility, intervention effectiveness or exhaustive field coverage.

## Bridge to the critical review

Table 34.8 provides an interpretive crosswalk from saved keyword vocabularies to the chapter's appraised sources and evidence boundaries. It is not a record-to-cluster join, a statement that every cited document is in the Scopus export, or a sequential eligibility funnel. No successive narrowed-map series was performed. Primary instruments and guidance may lack author keywords and are not made into artificial keyword nodes.
