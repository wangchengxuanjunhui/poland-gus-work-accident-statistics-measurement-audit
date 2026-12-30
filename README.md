# Poland GUS work accident statistics measurement audit, 2024-2025

Reproducible measurement audit of the annual Wypadki przy pracy yearbooks of Statistics Poland (GUS), covering the 2024-2025 yearbooks, 2011-2024 editions, the April 2026 preliminary release, GUS employment statistics and Eurostat ESAW data.

## What the study does

- Reconstructs 22 derived CSV panels (2,553 rows) from 48 frozen public sources with 162 construction assertions and 47 independent verification checks, both with zero failures.
- Verifies closure of the audited headline and subgroup tables (headline, 19 NACE sections, 16 provinces, seven days-lost bands, five establishment-size bands, nine age bands, eight seniority bands, ownership, employment status, 12 months and the collective-accident identity across 40 unit-year cells).
- Reconstructs implied employment from published rates and compares it with average GUS year-end employment, reporting both gap bases (7.36% of the implied midpoint and 6.859% of the GUS average in 2025).
- Documents days-lost denominator boundaries (42.49 and 43.38 against all-injured denominators 42.37 and 43.21), the agricultural implied-employment anomaly (174,220.4 to 122,968.8, -29.42%), occurrence-year versus registration-year differences, preliminary-to-final revisions, 14 adjacent edition pairs, the 2011 printed rate difference (8.34 against 8.15) and the Eurostat ESAW comparison.

## Contents (77 files excluding the manifest)

- `data/panels/` 22 derived CSV panels.
- `data/derived/` stage 1 and stage 2 results, verification outputs and source manifests.
- `data/docs/` analysis plan, data dictionary, stage 2 results, number reconciliation, robustness and external comparison notes, stage 2 decision record.
- `figures/` Figure 1 and Figure 2 at 600 dpi grayscale and 1200 dpi line versions in PNG and LZW TIFF, with source CSVs, captions and source metadata.
- `scripts/stage1/`, `scripts/stage2/`, `scripts/stage3/` data check, panel construction, independent verification, figure, checklist, manuscript builder v0.3, STROBE builder v0.3, supplementary updater v0.3 and numeric reconciliation v0.3 scripts.
- `docs/` STROBE checklist v3, supplementary tables S1-S7 (version 3), numeric traceability v0.3, innovation assessment, Gate B v1 and v2 adversarial reviews, argument-chain self-check, AI-use record, journal selection note and claim-evidence outline.
- `gates/` numeric reconciliation v0.3 (849 checks), quality gate outputs, correspondence-email check and Gate B v1 and v2 metadata.

## Reproduce

1. Read `data/derived/stage1_pl_source_manifest.json` and `data/derived/stage2_pl_source_manifest.json` for the 48 frozen source files and their SHA-256 hashes. The source documents are official publications available from the URLs recorded there.
2. Run `python scripts/stage1/stage1_data_check.py` with the frozen source files available.
3. Run `python scripts/stage2/build_pl_stage2_panels.py`, `python scripts/stage2/build_pl_external_panels.py`, `python scripts/stage2/stage2_pl_checks.py` and `python scripts/stage2/verify_pl_stage2.py` to rebuild and independently verify the 22 CSV panels (162 construction assertions and 47 independent checks).
4. Run `python scripts/stage3/make_figures_pl.py`, `python scripts/stage3/build_manuscript_pl_v03.py`, `python scripts/stage3/build_strobe_pl_v03.py`, `python scripts/stage3/update_supplementary_pl_v03.py` and `python scripts/stage3/reconcile_pl_v03_numbers.py` to regenerate the figures, manuscript source, checklist, supplementary tables and 849 numeric checks.

## Notes

- No individual-level or restricted data were used. All values are aggregate tables as printed in the frozen official documents.
- Source documents are not redistributed in this repository. Their official URLs and SHA-256 hashes are recorded in the stage 1 and stage 2 source manifests.
- No manuscript copy, title page, cover letter or submission record is included here.
