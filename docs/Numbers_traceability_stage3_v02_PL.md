# Numbers traceability: Poland GUS work accident statistics audit v0.2

> Date: 2026-12-31. Script: `_src/round030_poland/stage3/reconcile_pl_v02_numbers.py`. Result JSON: `stage3_v02_numbers_reconciliation.json`. Manuscript: `Manuscript_draft_v0.2_PL.md` (348 lines, SHA-256 `61d7e326268d5c1669d774c75a383f98772ab69eae1fb58859b1b9cc802cf072`).

## Summary

- Total checks: 803.
- Passed: 803.
- Failed: 0.
- Groups: structure 21 (21 pass, 0 fail), abstract 22 (22 pass, 0 fail), table1a 21 (21 pass, 0 fail), table1b 12 (12 pass, 0 fail), table2a 25 (25 pass, 0 fail), table2b 20 (20 pass, 0 fail), table3 27 (27 pass, 0 fail), table4a 22 (22 pass, 0 fail), table4b 12 (12 pass, 0 fail), narrative 377 (377 pass, 0 fail), references 49 (49 pass, 0 fail), figures 71 (71 pass, 0 fail), supplementary 22 (22 pass, 0 fail), strobe 16 (16 pass, 0 fail), title_page 14 (14 pass, 0 fail), stage2_inputs 6 (6 pass, 0 fail), v02_revisions 66 (66 pass, 0 fail).

## Source of numbers

All counts, rates, shares and derived quantities were recomputed from the 22 phase-2 CSV panels and `stage2_pl_results.json`; the 22 panels were built from 48 frozen public source files with SHA-256 checksums (Supplementary Table S1) and validated by 162 construction assertions and 47 independent verification assertions. Tables 1A, 1B, 2A, 2B, 3, 4A and 4B were parsed from the manuscript and compared cell by cell with source-derived expectations. Narrative checks verified that each key number appears in the manuscript text. Reference checks verified 34 APA entries, alphabetical order, citation of every entry, 29 unique DOI links and four ICSP self-citation entries. Figure checks verified PNG/TIFF mode and pixel equality at 600 dpi and 1200 dpi, source CSV consistency and caption identity. STROBE checks verified 34 items with 33 reported and 1 not applicable (97.1% of all items, 100% of applicable items).

## v0.2 revision coverage

The v0.2 reconciliation adds checks for the Gate B v1 adjudicated revisions: P0-1 public repository URL and methods citation, A1 days-lost denominators with both non-fatal and all-injured denominators and the double rounding of 42.49 to 43, A2 agricultural implied employment (-29.42%) and the other 18 sections (-2.56% to +2.56%), A3 CRediT and AI disclosure with named models, A4 database-scoped absence wording and removal of first, A5 audited headline wording and arithmetic closure versus epidemiological comparability, A6 both employment-gap bases, A8 worked examples, B1 rounded adolescent index, B3 2011 printed rate difference and model p-value reporting, B5 Table 3 verification units, B6 ESAW non-fatal bases, B8 edition pair count and nine fields, B9 rounded shares note, B10 conclusion scope, B12 OpenAlex note, B13 Polish literature clause, B14 Mazowieckie context, B15 no true-incidence estimate, B16 conclusion wording, and the four reference metadata completions.

## Next step

Gate B v2 re-review with at least two vendors including at least one vendor not in v1, confirming P0 clearance item by item; then Gate A page-by-page proof, Gate C mechanical check (including an author-identifier scan), stage 6 pre-submission check record, Cover Letter and submission package, then submission via ICSP ScholarOne.
