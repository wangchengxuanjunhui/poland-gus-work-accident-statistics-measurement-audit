# Numbers traceability: Poland GUS work accident statistics audit v0.3

> Date: 2026-12-31. Script: `_src/round030_poland/stage3/reconcile_pl_v03_numbers.py`. Result JSON: `stage3_v03_numbers_reconciliation.json`. Manuscript: `Manuscript_draft_v0.3_PL.md` (348 lines, SHA-256 `0ea1c997be8f50eab3ce97aad6fd82ffe2eda182b92144ba127a216c0be42261`).

## Summary

- Total checks: 849.
- Passed: 849.
- Failed: 0.
- Groups: structure 21 (21 pass, 0 fail), abstract 23 (23 pass, 0 fail), table1a 21 (21 pass, 0 fail), table1b 12 (12 pass, 0 fail), table2a 25 (25 pass, 0 fail), table2b 20 (20 pass, 0 fail), table3 27 (27 pass, 0 fail), table4a 22 (22 pass, 0 fail), table4b 12 (12 pass, 0 fail), narrative 390 (390 pass, 0 fail), references 49 (49 pass, 0 fail), figures 71 (71 pass, 0 fail), supplementary 22 (22 pass, 0 fail), strobe 16 (16 pass, 0 fail), title_page 14 (14 pass, 0 fail), stage2_inputs 6 (6 pass, 0 fail), v02_revisions 66 (66 pass, 0 fail), v03_revisions 32 (32 pass, 0 fail).

## Source of numbers

All counts, rates, shares and derived quantities were recomputed from the 22 phase-2 CSV panels and `stage2_pl_results.json`; the 22 panels were built from 48 frozen public source files with SHA-256 checksums (Supplementary Table S1) and validated by 162 construction assertions and 47 independent verification assertions. Tables 1A, 1B, 2A, 2B, 3, 4A and 4B were parsed from the manuscript and compared cell by cell with source-derived expectations. Narrative checks verified that each key number appears in the manuscript text. Reference checks verified 34 APA entries, alphabetical order, citation of every entry, 29 unique DOI links and four ICSP self-citation entries. Figure checks verified PNG/TIFF mode and pixel equality at 600 dpi and 1200 dpi, source CSV consistency and caption identity. STROBE checks verified 34 items with 33 reported and 1 not applicable (97.1% of all items, 100% of applicable items).

## v0.2 revision coverage

The v0.2 reconciliation adds checks for the Gate B v1 adjudicated revisions: P0-1 public repository URL and methods citation, A1 days-lost denominators with both non-fatal and all-injured denominators and the double rounding of 42.49 to 43, A2 agricultural implied employment (-29.42%) and the other 18 sections (-2.56% to +2.56%), A3 CRediT and AI disclosure with named models, A4 database-scoped absence wording and removal of first, A5 audited headline wording and arithmetic closure versus epidemiological comparability, A6 both employment-gap bases, A8 worked examples, B1 rounded adolescent index, B3 2011 printed rate difference and model p-value reporting, B5 Table 3 verification units, B6 ESAW non-fatal bases, B8 edition pair count and nine fields, B9 rounded shares note, B10 conclusion scope, B12 OpenAlex note, B13 Polish literature clause, B14 Mazowieckie context, B15 no true-incidence estimate, B16 conclusion wording, and the four reference metadata completions.

## v0.3 revision coverage

The v0.3 reconciliation repeats the full v0.2 check set (all tables, narrative numbers, references, figures, supplementary tables, STROBE and Title Page) with the updated v0.3 wording, and adds 32 v0.3 checks: D1 preliminary-to-final abstract wording, D2 2011 printed rate difference sentence in Conclusions, D3 cross-edition field wording (no count or share field differed; only days lost per injured person differed through printed precision in 2012 and 2016), D4 19 NACE section totals instead of duplicated totals, D5 percentage-base notes for Table 1B (-2.47% of the preliminary value) and the Prevention paragraph (2.54% of the final rate) with rechecked arithmetic, Q2 STROBE adaptation sentence, the ESAW metadata limitation sentence recorded for Qwen P1-2, L2 denominator definition (not printed) wording, L4 prior-audit search wording, the two-round AI disclosure with v2 models and timeouts, unchanged length (348 lines), nine changed lines relative to v0.2, identical references, tables and figure captions from REFERENCES onward, and the Supplementary Tables v3 header-only update.

## Next step

Gate A page-by-page proof and Gate C mechanical check (including a main-file author-identifier scan), public repository update to v0.3 with anonymous readback, stage 6 pre-submission check record, Cover Letter and submission package, then submission via ICSP ScholarOne.
