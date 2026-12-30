# -*- coding: utf-8 -*-
"""Build the English STROBE checklist for the Poland GUS work accident statistics audit v0.3.

All line anchors are re-derived from Manuscript_draft_v0.3_PL.md by locating paragraph starts;
assertions verify each anchor line.
"""
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-波兰GUS工作事故统计测量审计"
MS = S3 / "Manuscript_draft_v0.3_PL.md"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


text = MS.read_text(encoding="utf-8")
lines = text.splitlines()


def find(prefix, start=1):
    for i, l in enumerate(lines, 1):
        if i >= start and l.startswith(prefix):
            return i
    raise AssertionError(prefix)


# anchor line numbers by content
L = {
    "title": find("# Measuring Poland's"),
    "abstract": find("## ABSTRACT"),
    "abstract_para": find("Poland's GUS work accident yearbooks"),
    "intro_h": find("## INTRODUCTION"),
    "p1": find("Statistics on accidents at work"),
    "p2": find("Official statistics quality frameworks"),
    "p3": find("Polish studies have described"),
    "p4": find("The GUS product contains"),
    "p5": find("This audit evaluated"),
    "p6": find("The audit contributes three elements"),
    "p7": find("In 2025, GUS reported 66,733 injured persons, comprising 190 deaths, 496 serious injuries and 66,047 other injuries, and a rate"),
    "methods_h": find("## MATERIALS AND METHODS"),
    "m_data": find("### Data sources and freeze"),
    "m_data_p": find("All sources are public aggregate products"),
    "m_def": find("### Definitions and scope"),
    "m_def_p": find("A work accident is a sudden event"),
    "m_pan": find("### Panels and audit checks"),
    "m_pan_p": find("Twenty-two comma-separated values"),
    "m_ver": find("### Verification, reporting and ethics"),
    "m_ver_p": find("Two independent scripts were used"),
    "results_h": find("## RESULTS"),
    "r_head": find("### Headline counts and table closure"),
    "r_head_p": find("In 2025, GUS reported 66,733 injured persons, comprising 190 deaths, 496 serious injuries and 66,047 other injuries (Table 1A)"),
    "r_sec": find("### Section structure and rates"),
    "r_pre": find("### Preliminary-to-final revisions"),
    "r_occ": find("### Occurrence year and registration year"),
    "r_cross": find("### Cross-edition consistency and the 2023 card revision"),
    "r_den": find("### Implied denominators and external comparison"),
    "r_agr": find("### Section-level implied employment and the agricultural anomaly"),
    "r_cov": find("### Coverage boundaries and printed differences"),
    "disc_h": find("## DISCUSSION"),
    "d_prin": find("### Principal findings"),
    "d_cmp": find("### Comparison with prior work"),
    "d_p2": find("The denominator result aligns with international evidence"),
    "d_p3": find("The ESAW comparison is consistent"),
    "d_imp": find("### Implications for reporting and use"),
    "d_prev": find("### Prevention and policy use"),
    "d_lim": find("### Limitations"),
    "d_fut": find("### Future directions"),
    "concl_h": find("## CONCLUSIONS"),
    "concl_p": find("Poland's official work accident yearbooks for 2024–2025"),
    "ack_p": find("The author thanks Statistics Poland"),
    "doi_p": find("The author reports there are no competing interests"),
    "fund_p": find("No funding was obtained"),
    "cred_p": find("The sole author contributed Conceptualization"),
    "ai_p": find("Generative artificial intelligence tools were used"),
    "da_p": find("All source documents are publicly available"),
    "refs_h": find("## REFERENCES"),
    "tables_h": find("## TABLES"),
    "figcap_h": find("## FIGURE CAPTIONS"),
}

# content assertions for key anchors
assert lines[L["abstract_para"] - 1].startswith("Poland's GUS work accident yearbooks")
assert lines[L["p5"] - 1].startswith("This audit evaluated")
assert lines[L["p6"] - 1].startswith("The audit contributes three elements")
assert lines[L["r_head_p"] - 1].startswith("In 2025, GUS reported 66,733")
assert lines[L["d_prin"] - 1].startswith("### Principal findings")
assert lines[L["d_lim"] - 1].startswith("### Limitations")
assert lines[L["concl_p"] - 1].startswith("Poland's official work accident yearbooks")
assert lines[L["refs_h"] - 1] == "## REFERENCES"
assert lines[L["tables_h"] - 1] == "## TABLES"
assert lines[L["figcap_h"] - 1] == "## FIGURE CAPTIONS"

ms_sha = sha256(MS)
n_lines = len(lines)
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
abs_words = len(abstract.split())

a = L
def loc(*names, extra=""):
    nums = []
    for n in names:
        nums.append(str(a[n]) if isinstance(n, str) else str(n))
    s = "; ".join(nums)
    return s + (("; " + extra) if extra else "")


items = [
    ("1a", "Study design in title or abstract", "Reported", loc("title", "abstract", "abstract_para"), "Title and abstract name the study as a reproducibility and consistency audit"),
    ("1b", "Informative and balanced abstract", "Reported", loc("abstract_para"), f"Unstructured single-paragraph abstract of {abs_words} words (limit 150): purpose, methods, key results, conclusion"),
    ("2", "Scientific background and rationale", "Reported", loc("p1", "p2", "p3", "p4"), "Official work accident statistics, quality frameworks, Polish sector literature and product features"),
    ("3", "Objectives and prespecified questions", "Reported", loc("p5", "p6"), "Seven research questions RQ1–RQ7 and three stated contributions"),
    ("4", "Study design", "Reported", loc("m_data_p", "m_def_p", "m_pan_p"), "Descriptive measurement audit of aggregate official statistics"),
    ("5", "Setting, locations, relevant dates", "Reported", loc("m_data_p", "m_def_p"), "Poland, 2010–2025 series, 2024–2025 yearbooks, 2011–2024 editions, sources frozen 31 December 2026"),
    ("6a", "Eligibility criteria and sources of data", "Reported", loc("m_data_p", "m_pan_p"), "48 frozen files: GUS 2024–2025 editions, 2011–2024 historical editions, preliminary press release, employment statistics and Eurostat ESAW"),
    ("6b", "Numbers at each stage of participant flow", "Not applicable", loc("m_pan_p"), "No individual participants; the unit of analysis is the published table cell, unit or year"),
    ("7", "Clearly defined outcomes and other variables", "Reported", loc("m_def_p", "m_pan_p", "r_head_p", "r_sec"), "Injured persons, fatal, serious and other injuries, rates, 19 NACE sections, 16 provinces, days-lost, size, age, seniority, ownership, employment status, months and collective-accident identity"),
    ("8", "Data sources and details of assessment", "Reported", loc("m_data_p", "m_def_p", "m_pan_p", "r_den"), "GUS tables, annual reports, preliminary press release, employment statistics, Eurostat ESAW hsw_n2_01 and hsw_n2_02"),
    ("9", "Efforts to address potential sources of bias", "Reported", loc("m_pan_p", "m_ver_p", "r_cross", "d_lim"), "Cell-level closure, Decimal rate recomputation, implied denominator interval, cross-edition comparison, independent verification and limitations"),
    ("10", "How study size was arrived at", "Reported", loc("m_data_p"), "All 48 frozen public files and all published cells; exhaustive rather than sampled"),
    ("11", "Handling of quantitative variables and groupings", "Reported", loc("m_pan_p", "r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den", "r_agr"), "Counts, published rates, percentages, changes, implied denominators, bands and NACE/province groups"),
    ("12a", "Statistical methods including confounding control", "Reported", loc("m_pan_p", "m_ver_p"), "Descriptive procedures; no confounding adjustment because no individual data were used"),
    ("12b", "Subgroup and interaction analyses", "Reported", loc("m_pan_p", "r_sec"), "19 NACE sections, 16 provinces, seven days-lost bands, five size bands, nine age bands, eight seniority bands, ownership and employment status"),
    ("12c", "Loss to follow-up", "Reported", loc("m_data_p"), "No follow-up; completeness of frozen files checked by byte count and SHA-256"),
    ("12d", "Missing data", "Reported", loc("m_pan_p"), "No value imputed; source dashes stored as zero only in count panels; key blanks preserved as missing and described in text and Table 4B"),
    ("12e", "Sensitivity analyses", "Reported", loc("m_pan_p", "r_cross", "r_den", "r_agr", "d_lim"), "Fourteen adjacent edition pairs, rounding interval for implied denominators, alternative rate totals, alternative days-lost denominators, exploratory breakpoint model, section implied-employment comparison and ESAW comparison"),
    ("13a", "Numbers at each stage (participants or equivalent)", "Reported", loc("m_data_p", "r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den", "r_agr", "r_cov"), "48 source files, 22 panels, 2,553 rows, 162 construction assertions, 47 independent checks, 40 unit-year identities and 34 references"),
    ("13b", "Reasons for non-participation or non-response", "Reported", loc("r_cov", "d_lim"), "No participation; scope exclusions described (private farms, defence and public security non-civilian staff, injuries abroad, KRUS and ZUS separate schemes)"),
    ("13c", "Flow diagram", "Reported", loc("m_pan_p", "m_ver_p"), "No flow design; the source-to-panel path is described in text and Supplementary Table S1"),
    ("14a", "Descriptive characteristics", "Reported", loc("r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den", "r_agr", "r_cov"), "Series levels, rates, section composition, distribution by bands, revisions, occurrence differences, denominators and coverage boundaries"),
    ("14b", "Number of outcome events or summary measures", "Reported", loc("r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den", "r_agr", "r_cov"), "All counts, differences, shares, ratios and rates reported with their base or denominator"),
    ("14c", "Missing data for each variable", "Reported", loc("m_pan_p", "r_cov", "d_lim"), "Not-applicable cells identified (2024–2025 yearbooks compared; 2011 printed rate difference unresolved; 2025 values subject to later revision); no other missing data"),
    ("15", "Numbers of outcome events or summary measures", "Reported", loc("r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den", "r_agr", "r_cov"), "All series, section, distribution, revision, denominator and external counts with their definitions"),
    ("16a", "Unadjusted and adjusted estimates with precision", "Reported", loc("r_head_p", "r_sec", "r_pre", "r_occ", "r_cross", "r_den"), "Descriptive counts, percentages and rates rounded as published; no adjusted estimates because no individual data"),
    ("16b", "Category boundaries", "Reported", loc("m_def_p", "m_pan_p", "r_sec"), "Work accident definition, 6-month death limit, 2023 statistical card, NACE Rev. 2 A–S, 16 provinces, days-lost bands, size and age bands"),
    ("16c", "Translate relative risk into absolute risk", "Reported", loc("r_head_p", "r_sec", "r_den", "d_prev"), "Absolute counts, shares, implied employment and gaps reported directly; no relative risk computed"),
    ("17", "Other analyses: subgroups and sensitivity", "Reported", loc("m_pan_p", "r_pre", "r_occ", "r_cross", "r_den", "r_agr", "r_cov"), "Cross-edition comparison, preliminary-to-final comparison, occurrence-year comparison, breakpoint model, section implied-employment comparison and external benchmarks"),
    ("18", "Key results with reference to objectives", "Reported", loc("d_prin", "d_cmp"), "Principal findings answer RQ1–RQ7 and are compared with prior work"),
    ("19", "Limitations", "Reported", loc("d_lim"), "Aggregate tables only, denominators not published, 2025 may be revised, 2011 printed rate difference unresolved, days-lost denominator excludes fatal accident victims, agricultural implied-employment anomaly, exploratory model, ESAW decomposition unavailable, search limits"),
    ("20", "Cautious overall interpretation", "Reported", loc("d_prin", "d_imp", "d_prev", "d_lim", "concl_p"), "Interpretation bounded by published aggregates; no causal or true-incidence claims"),
    ("21", "Generalisability", "Reported", loc("d_p3", "d_lim"), "Transferable procedure described; no generalisation to other jurisdictions without same-definition data"),
    ("22", "Funding", "Reported", loc("ack_p", "doi_p", "fund_p", "cred_p", "ai_p", "da_p", extra=f"{a['refs_h'] + 1}-{a['tables_h'] - 1}; Title Page"), "No funding; declaration of interest, CRediT contribution, generative AI use and data availability stated; author name and contact on the Title Page"),
]

reported = sum(1 for it in items if it[2] == "Reported")
na = sum(1 for it in items if it[2] == "Not applicable")
partial = sum(1 for it in items if it[2] == "Partial")
assert len(items) == 34
assert reported == 33 and na == 1 and partial == 0

doc = []
doc.append("# STROBE Statement Checklist (adapted to aggregate official statistics): Poland GUS work accident statistics measurement audit, 2024–2025")
doc.append("")
doc.append(f"> Manuscript: Manuscript_draft_v0.3_PL.md ({n_lines} lines, SHA-256 {ms_sha}). Line numbers refer to that file. Date: 31 December 2026.")
doc.append("> Reporting framework: STROBE statement adapted to aggregate official statistics. Target journal format: International Journal of Injury Control and Safety Promotion (ICSP) Original Article.")
doc.append("")
doc.append("| Item | STROBE recommendation (short) | Status | Manuscript location (line) | Note |")
doc.append("|---|---|---|---|---|")
for it in items:
    doc.append(f"| {it[0]} | {it[1]} | {it[2]} | {it[3]} | {it[4]} |")
doc.append("")
doc.append("## Summary")
doc.append("")
doc.append("- Items assessed: 34 subitems of the 22-item STROBE statement.")
doc.append(f"- Reported: {reported}.")
doc.append(f"- Not applicable: {na} (item 6b, no individual participants).")
doc.append(f"- Partial: {partial}.")
doc.append(f"- Applicable items reported: {reported} of {reported} (100%).")
doc.append(f"- All items: {reported} of {len(items)} ({reported / len(items) * 100:.1f}%).")
doc.append("")

p = S3 / "STROBE_checklist_en_v3_PL.md"
p.write_text("\n".join(doc) + "\n", encoding="utf-8")
meta = {
    "manuscript": MS.name,
    "manuscript_lines": n_lines,
    "manuscript_sha256": ms_sha,
    "abstract_words": abs_words,
    "items": len(items),
    "reported": reported,
    "not_applicable": na,
    "partial": partial,
    "reported_pct_all": round(reported / len(items) * 100, 1),
    "reported_pct_applicable": 100.0,
    "strobe_bytes": p.stat().st_size,
    "strobe_sha256": sha256(p),
    "anchors": L,
}
(S3 / "strobe_pl_v03_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: meta[k] for k in ("manuscript_lines", "abstract_words", "items", "reported", "not_applicable", "reported_pct_all", "strobe_bytes")}, ensure_ascii=False))
print("anchors", L)
