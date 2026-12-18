# Academic-subset coverage diagnostic

The completed corpus contains 70 sources, including35 academic reports. ExactDOI matching against the existing broad Scopus export finds16 academic records,15 with author keywords. At minimum occurrence 2, the matched records yield7 nodes,9 links and component sizes6 and1. This is a coverage-limited diagnostic, not the network of all 35 selected academic reports. Different versions/DOIs, later sources and search coverage can affect matching. Unmatched records are not treated as having no keywords, and author-created terms are not substituted for missing author keywords.

The chapter uses the cleaned broad map for orientation and the 70-source evidence matrix for substantive synthesis. No incomplete selected-subset map is presented as complete. Approximate25–40 nodes and3–5 clusters are editorial heuristics, not parameter-tuning targets or general validity tests.

Interpretive theme bridges in Table34.1 and the evidence matrix are separate from VOSviewer cluster membership. No source is assigned to a cluster merely because the review connects its argument to a keyword.

Run scripts/check_selected_density.py --scopus-csv YOUR_LAWFULLY_OBTAINED_EXPORT.csv with networkx available.
