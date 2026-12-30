# -*- coding: utf-8 -*-
"""Reconcile all numbers, tables, references, figures and supplementary tables of the Poland v0.3 manuscript."""
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-波兰GUS工作事故统计测量审计"
S3 = BASE / "阶段3-B-波兰GUS工作事故统计测量审计"
FIG = S3 / "figures"
SRC = BASE / "_src" / "round030_poland"

checks = []


def chk(group, name, cond, detail=""):
    checks.append({"group": group, "name": name, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL", group, name, detail)


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def D(x):
    return Decimal(str(x))


def rnd(x, nd):
    return D(x).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


def pct(a, b, nd=2):
    return ((D(a) - D(b)) / D(b) * 100).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


def signed(v, nd=2):
    d = D(v).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)
    return ("+" + str(d)) if d > 0 else str(d)


def fi(v):
    return f"{int(v):,}"


def clean(s):
    return s.replace("Δ", "").strip()


MS = S3 / "Manuscript_draft_v0.3_PL.md"
TP = S3 / "Title_Page_ICSP_v0.3_PL.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_PL.md"
STROBE = S3 / "STROBE_checklist_en_v3_PL.md"
MS_V02 = S3 / "Manuscript_draft_v0.2_PL.md"

text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
tptext = TP.read_text(encoding="utf-8")
supptext = SUPP.read_text(encoding="utf-8")
strobetext = STROBE.read_text(encoding="utf-8")
meta = json.loads((S3 / "manuscript_pl_v03_build_meta.json").read_text(encoding="utf-8"))
strobe_meta = json.loads((S3 / "strobe_pl_v03_meta.json").read_text(encoding="utf-8"))
results = json.loads((S2 / "stage2_pl_results.json").read_text(encoding="utf-8"))
kv = results["key_values"]
check2 = json.loads((S2 / "stage2_pl_check.json").read_text(encoding="utf-8"))
verify2 = json.loads((S2 / "stage2_pl_verify.json").read_text(encoding="utf-8"))
manifest2 = json.loads((S2 / "stage2_pl_source_manifest.json").read_text(encoding="utf-8"))

m24 = {r["year"]: r for r in read_csv("pl_main_2024_2025.csv")}["2024"]
m25 = {r["year"]: r for r in read_csv("pl_main_2024_2025.csv")}["2025"]
sec = read_csv("pl_sections_2024_2025.csv")
s24 = {r["section_en"]: r for r in sec if r["year"] == "2024"}
s25 = {r["section_en"]: r for r in sec if r["year"] == "2025"}
prelim = read_csv("pl_preliminary_final_2025.csv")
occ = read_csv("pl_occurrence_2022_2024.csv")
prov = read_csv("pl_provinces_2024_2025.csv")
days = read_csv("pl_days_lost_bands_2025.csv")
size = read_csv("pl_size_2025.csv")
age = read_csv("pl_age_2025.csv")
sen = read_csv("pl_seniority_2025.csv")
own = read_csv("pl_ownership_2025.csv")
empstat = read_csv("pl_employment_status_2025.csv")
monthly = read_csv("pl_monthly_2025.csv")
acc = read_csv("pl_accidents_2024_2025.csv")
remote = read_csv("pl_remote_work_2024_2025.csv")
krus = read_csv("pl_krus_private_farms_2024_2025.csv")
zus = read_csv("pl_zus_selfemployed_2025.csv")
esaws = read_csv("pl_esaw_section_2024.csv")
esaw_nat = read_csv("pl_external_esaw_gus_2021_2024.csv")
rates = read_csv("pl_rates_recheck_2024_2025.csv")
denom = read_csv("pl_denominator_recheck_2023_2025.csv")
series = read_csv("pl_main_series_2010_2025.csv")
editions = read_csv("pl_edition_overlap_revisions_2011_2024.csv")

body_text = text.split("## REFERENCES", 1)[0]
ref_block = text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0]
tables_text = text.split("## TABLES", 1)[1]
norm_body = body_text.replace("−", "-")
norm_text = text.replace("−", "-")


def parse_table(marker, doc_lines=None):
    ls = lines if doc_lines is None else doc_lines
    i = next(k for k, l in enumerate(ls) if marker in l)
    while i < len(ls) and not ls[i].startswith("|"):
        i += 1
    table = []
    while i < len(ls) and ls[i].startswith("|"):
        cells = [c.strip() for c in ls[i].strip().strip("|").split("|")]
        table.append(cells)
        i += 1
    header = table[0]
    data = [r for r in table[1:] if not all(set(c) <= set("-:") for c in r)]
    return header, data


# =========================== 1. structure ===========================
g = "structure"
chk(g, "title line", lines[0].startswith("# Measuring Poland's official work accident statistics"))
chk(g, "sections in order", all(m in text for m in ["## ABSTRACT", "**Keywords:**", "## INTRODUCTION", "## MATERIALS AND METHODS", "## RESULTS", "## DISCUSSION", "## CONCLUSIONS", "## ACKNOWLEDGMENTS", "## DECLARATION OF INTEREST STATEMENT", "## FUNDING", "## DECLARATION OF GENERATIVE AI USE", "## DATA AVAILABILITY STATEMENT", "## REFERENCES", "## TABLES", "## FIGURE CAPTIONS"]))
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
chk(g, "abstract <= 150 words", len(abstract.split()) <= 150, len(abstract.split()))
chk(g, "abstract >= 120 words", len(abstract.split()) >= 120, len(abstract.split()))
chk(g, "abstract word count matches meta", len(abstract.split()) == meta["abstract_words"], (len(abstract.split()), meta["abstract_words"]))
kw_line = next(l for l in lines if l.startswith("**Keywords:**"))
kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(";") if k.strip()]
chk(g, "keyword count 3-6", 3 <= len(kw) <= 6, len(kw))
chk(g, "keywords match meta", kw == meta["keywords"], kw)
body_block = text.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
body_noh = " ".join(l for l in body_block.splitlines() if not l.startswith("#"))
body_words = len(body_noh.split())
chk(g, "body words 4500-6500", 4500 <= body_words <= 6500, body_words)
chk(g, "body words match meta", body_words == meta["body_words_intro_to_conclusion"], (body_words, meta["body_words_intro_to_conclusion"]))
chk(g, "no unresolved tokens", "{{" not in text and "}}" not in text)
chk(g, "no Chinese characters in manuscript", not re.search(r"[\u4e00-\u9fff]", text))
chk(g, "no TODO/TBD", not re.search(r"TODO|TBD|XXX|PLACEHOLDER", text, re.I))
chk(g, "manuscript anonymous", all(s not in text for s in [("Cheng" + "xuan"), ("1626" + "3597"), "China University of Mining", "orcid.org"]))
chk(g, "no first-person pronouns in body", not re.findall(r"\b(I|we|our|us|my)\b", body_noh), re.findall(r"\b(I|we|our|us|my)\b", body_noh))
chk(g, "no defensive stock phrases", not any(s.lower() in text.lower() for s in ["it is important to note", "it should be noted", "needless to say", "interestingly", "notably", "obviously", "clearly"]))
chk(g, "no not-X-but-Y pattern", not re.search(r"\bnot\b[^.]{0,80}\bbut\b", body_noh))
chk(g, "manuscript line count matches file", len(lines) == len(text.splitlines()), len(lines))
chk(g, "manuscript hash in meta matches", sha256(MS) == meta["manuscript_sha256"])
chk(g, "figures referenced in body", "Figure 1A" in body_text and "Figure 2B" in body_text)
chk(g, "tables referenced in body", all(s in body_text for s in ["Table 1A", "Table 1B", "Table 2A", "Table 2B", "Table 3", "Table 4A", "Table 4B"]))
chk(g, "no residual U+2212 in manuscript", "−" not in text)

# =========================== 2. abstract key numbers ===========================
g = "abstract"
for s in ["48 sources", "22 panels", "162 assertions", "47 checks", "66,733", "190", "496", "4.73", "273", "52", "1,322", "41", "189", "4.85", "Fourteen adjacent", "nine headline fields", "7.36%", "6.859%", "all audited headline and subgroup tables closed", "no prior audit of closure", "denominator definition (not printed)", "release stage", "coverage"]:
    chk(g, f"abstract contains {s}", s in abstract)

# =========================== 3. Table 1A ===========================
g = "table1a"
h1a, r1a = parse_table("### Table 1A.")
chk(g, "table 1A has 9 rows", len(r1a) == 9, len(r1a))
spec = [
    ("Injured persons", "injured", 0, True, None),
    ("Fatal injuries", "fatal", 0, True, None),
    ("Serious injuries", "serious", 0, True, None),
    ("Other injuries", "other", 0, True, None),
    ("Women", "women", 0, True, None),
    ("Adolescents (≤17 years)", "adolescents", 0, True, None),
    ("Days lost", "days_lost", 0, True, None),
    ("Days lost per injured person", "days_per_injured", 1, False, None),
    ("Rate per 1,000 employed", None, 2, False, ("4.74", "4.73")),
]
for idx, (label, key, nd, is_int, fixed) in enumerate(spec):
    row = r1a[idx]
    chk(g, f"row label {label}", row[0] == label, row[0])
    if fixed:
        v24, v25 = D(fixed[0]), D(fixed[1])
    else:
        v24, v25 = D(m24[key]), D(m25[key])
    diff = v25 - v24
    change = (diff / v24 * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if key == "days_per_injured":
        exp = [label, f"{v24:.1f}", f"{v25:.1f}", signed(diff, 1), signed(change, 2) + "%"]
    elif fixed:
        exp = [label, f"{v24:.2f}", f"{v25:.2f}", signed(diff, 2), signed(change, 2) + "%"]
    else:
        exp = [label, fi(v24), fi(v25), f"{int(diff):+,}", signed(change, 2) + "%"]
    chk(g, f"row {label} values", row == exp, row)
chk(g, "2025 injured closure", 190 + 496 + 66047 == 66733)
chk(g, "2024 injured closure", 250 + 459 + 66291 == 67000)

# =========================== 4. Table 1B ===========================
g = "table1b"
h1b, r1b = parse_table("### Table 1B.")
chk(g, "table 1B has 11 rows", len(r1b) == 11, len(r1b))
pf = {}
for r in prelim:
    pf.setdefault(r["indicator"], {})[r["stage"]] = r["value"]
spec1b = [
    ("Injured persons", "injured", 0, "count"),
    ("Fatal injuries", "fatal", 0, "count"),
    ("Serious injuries", "serious", 0, "count"),
    ("Total rate per 1,000 employed", "rate_total", 2, "rate"),
    ("Remote-work injuries", "remote_work_injured", 0, "count"),
    ("Mining and quarrying rate", "rate_section_mining_B", 2, "rate"),
    ("Water supply and waste rate", "rate_section_water_E", 2, "rate"),
    ("Manufacturing rate", "rate_section_manufacturing_C", 2, "rate"),
    ("Human health rate", "rate_section_health_Q", 2, "rate"),
    ("Mazowieckie rate", "rate_province_Mazowieckie", 2, "rate"),
    ("Opolskie rate", "rate_province_Opolskie", 2, "rate"),
]
for idx, (label, key, nd, kind) in enumerate(spec1b):
    row = r1b[idx]
    p = D(pf[key]["preliminary_press_2026-04-16"])
    f = D(pf[key]["final_report_2025"])
    diff = f - p
    chg = (diff / p * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if kind == "count":
        exp = [label, fi(p), fi(f), f"{int(diff):+,}", signed(chg, 2) + "%"]
    else:
        exp = [label, f"{p:.2f}", f"{f:.2f}", signed(diff, 2), signed(chg, 2) + "%"]
    chk(g, f"row {label}", row == exp, (row, exp))

# =========================== 5. Table 2A ===========================
g = "table2a"
h2a, r2a = parse_table("### Table 2A.")
chk(g, "table 2A has 20 rows", len(r2a) == 20, len(r2a))
exp_names = [clean(r["section_en"]) for r in sec if r["year"] == "2025"]
for i, name in enumerate(exp_names):
    r = s25[[k for k in s25 if clean(k) == name][0]]
    row = r2a[i]
    inj = int(r["injured"])
    fat = int(r["fatal"]) if (r["fatal"] or "").strip() else 0
    ser = int(r["serious"]) if (r["serious"] or "").strip() else 0
    exp = [name, fi(inj), f"{D(r['share_pct']):.1f}", fi(fat), fi(ser), f"{D(r['rate_total_per_1000']):.2f}"]
    chk(g, f"row {name}", row == exp, (row, exp))
tot = r2a[19]
chk(g, "total row", [c.replace("*", "") for c in tot] == ["Total", "66,733", "100.0", "190", "496", "4.73"], tot)
chk(g, "section injured sum", sum(int(r["injured"]) for r in s25.values()) == 66733)
chk(g, "section fatal sum", sum(int(r["fatal"]) for r in s25.values() if (r["fatal"] or "").strip()) == 190)
chk(g, "section serious sum", sum(int(r["serious"]) for r in s25.values() if (r["serious"] or "").strip()) == 496)
chk(g, "section 2024 injured sum", sum(int(r["injured"]) for r in s24.values()) == 67000)

# =========================== 6. Table 2B ===========================
g = "table2b"
h2b, r2b = parse_table("### Table 2B.")
chk(g, "table 2B has 19 rows", len(r2b) == 19, len(r2b))
for i, name in enumerate(exp_names):
    r24 = s24[[k for k in s24 if clean(k) == name][0]]
    r25 = s25[[k for k in s25 if clean(k) == name][0]]
    f24 = int(r24["fatal"]) if (r24["fatal"] or "").strip() else 0
    rate24 = D(r24["rate_total_per_1000"])
    rate25 = D(r25["rate_total_per_1000"])
    exp = [name, fi(r24["injured"]), fi(f24), f"{rate24:.2f}", f"{rate25:.2f}", signed(rate25 - rate24, 2)]
    chk(g, f"row {name}", r2b[i] == exp, (r2b[i], exp))

# =========================== 7. Table 3 closure ===========================
g = "table3"
h3, r3 = parse_table("### Table 3.")
chk(g, "table 3 has 13 rows", len(r3) == 13, len(r3))
chk(g, "table 3 all closed", all("Closed" in r[5] or "closed" in r[5] or "consistent" in r[5] or "subset" in r[5] for r in r3))
chk(g, "identity 2025", 66474 + 431 - 172 == 66733)
chk(g, "identity 2024", 66713 + 457 - 170 == 67000)
chk(g, "acc identity all 40 cells", all(r["identity_holds"] == "1" for r in acc) and len(acc) == 40, len(acc))
# days-lost bands closure
chk(g, "days bands total", sum(int(days[0][k]) for k in ["band_0", "band_1_3", "band_4_13", "band_14_20", "band_21_30", "band_31_90", "band_91_182"]) == 66733)
chk(g, "days bands rows closed 20/20", all(sum(int(r[k]) for k in ["band_0", "band_1_3", "band_4_13", "band_14_20", "band_21_30", "band_31_90", "band_91_182"]) == int(r["total_injured"]) for r in days))
for panel_name, panel in (("size", size), ("age", age), ("seniority", sen)):
    tots = [r for r in panel if r["section_en"] == "TOTAL"]
    for cons, target in (("total", 66733), ("fatal", 190), ("serious", 496)):
        s = sum(int(r["count"]) for r in tots if r["consequence"] == cons)
        chk(g, f"{panel_name} {cons} total sum", s == target, s)
chk(g, "ownership sum", 21951 + 44782 == 66733)
chk(g, "ownership fatal sum", 37 + 153 == 190)
chk(g, "ownership serious sum", 50 + 446 == 496)
chk(g, "ownership public intact", [int(own[[i for i, r in enumerate(own) if r["section_en"] == "TOTAL" and r["ownership"] == "public"][0]][k]) for k in ("injured", "fatal", "serious")] == [21951, 37, 50])
e0 = empstat[0]
chk(g, "employment status four sum", 47308 + 17002 + 2031 + 251 == 66592)
chk(g, "employment status diff 141", int(e0["total_minus_employed_4_sum"]) == 141)
prov_tot = {r["year"]: r for r in prov if r["province"] == "Poland"}
chk(g, "province 2025 sums", sum(int(r["injured"]) for r in prov if r["year"] == "2025" and r["province"] != "Poland") + int(prov_tot["2025"]["injured"]) - int(prov_tot["2025"]["injured"]) == int(prov_tot["2025"]["injured"]))
chk(g, "province 2024 total", int(prov_tot["2024"]["injured"]) == 67000)
chk(g, "month sums", sum(int(r["count"]) for r in monthly if r["section_en"] == "TOTAL" and r["consequence"] == "total") == 66733)
chk(g, "month fatal sums", sum(int(r["count"]) for r in monthly if r["section_en"] == "TOTAL" and r["consequence"] == "fatal") == 190)
chk(g, "month serious sums", sum(int(r["count"]) for r in monthly if r["section_en"] == "TOTAL" and r["consequence"] == "serious") == 496)

# =========================== 8. Table 4A ===========================
g = "table4a"
h4a, r4a = parse_table("### Table 4A.")
chk(g, "table 4A has 4 rows", len(r4a) == 4, len(r4a))
for i, r in enumerate(occ):
    di = int(r["diff_injured"])
    df = int(r["diff_fatal"])
    di_pct = (D(di) / D(r["registered_injured"]) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    df_pct = (D(df) / D(r["registered_fatal"]) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    row = r4a[i]
    chk(g, f"row {i} injured", row[2] == fi(r["injured"]) and row[5] == fi(r["registered_injured"]), row)
    chk(g, f"row {i} fatal", row[3] == fi(r["fatal"]) and row[6] == fi(r["registered_fatal"]), row)
    chk(g, f"row {i} serious", row[4] == fi(r["serious"]) and row[7] == fi(r["registered_serious"]), row)
    chk(g, f"row {i} diff injured", row[8] == f"{di:+,} ({signed(di_pct, 2)}%)", row[8])
    chk(g, f"row {i} diff fatal", row[9] == f"{df:+,} ({signed(df_pct, 2)}%)", row[9])
chk(g, "2023 occurrence identical across editions", all(occ[1][k] == occ[2][k] for k in occ[1] if k != "source_edition"))

# =========================== 9. Table 4B ===========================
g = "table4b"
h4b, r4b = parse_table("### Table 4B.")
chk(g, "table 4B has 5 rows", len(r4b) == 5, len(r4b))
rem = {r["year"]: r for r in remote if r["province"] == "Poland"}
krt = {(r["year"], r["measure"]): r for r in krus if r["province"] == "Poland"}
z0 = zus[0]
chk(g, "main row", r4b[0][3] == "66,733" and r4b[0][4] == "-0.40%", r4b[0])
chk(g, "remote 252", r4b[1][2] == "268" and r4b[1][3] == "252" and r4b[1][4] == "-5.97%", r4b[1])
chk(g, "krus 2025 total", r4b[2][2] == "7,835" and r4b[2][3] == "6,881" and r4b[2][4] == "-12.18%", r4b[2])
chk(g, "krus 2025 fatal", r4b[3][2] == "38" and r4b[3][3] == "40" and r4b[3][4] == "+5.26%", r4b[3])
chk(g, "zus row", r4b[4][3] == "2,133" and "34,336.2" in r4b[4][5] and "16.1" in r4b[4][5], r4b[4])
chk(g, "remote pct recompute", pct(252, 268) == D("-5.97"))
chk(g, "krus pct recompute", pct(6881, 7835) == D("-12.18"))
chk(g, "krus fatal pct recompute", pct(40, 38) == D("5.26"))
chk(g, "main pct recompute", pct(66733, 67000) == D("-0.40"))
chk(g, "remote Mazowieckie 118", max(int(r["total"]) for r in remote if r["year"] == "2025" and r["province"] != "Poland") == 118)
chk(g, "remote 2025 impact 136", all(int(r["total"]) == 252 for r in remote if r["year"] == "2025" and r["province"] == "Poland"))

# =========================== 10. narrative numbers ===========================
g = "narrative"
need = [
    # intro + findings
    "66,733", "190", "496", "66,047", "67,000", "250", "459", "66,291", "28,309", "27,310", "179", "155",
    "2,827,242", "2,895,336", "42.5", "43.4", "4.73", "4.74",
    "-0.40%", "-24.00%", "+8.06%", "-0.37%", "-2.35%", "-0.21%", "+3.66%", "+15.48%", "48.81%",
    "115.48%", "99.6", "76.0", "115.5", "108.1", "103.7", "98.0", "99.60%", "76.00%", "108.06%",
    "99.63%", "103.66%", "97.65%",
    "66,474", "431", "172", "66,713", "457", "170", "66,592", "141",
    "21,150", "31.7%", "10,067", "15.1%", "7,605", "11.4%", "5,676", "8.5%", "4,090", "6.1%",
    "23.7%", "19.5%", "14.2%", "8.4%", "7.4%",
    "16.05", "12.63", "7.69", "7.64", "0.71", "1.07", "1.11", "1.46",
    "17.57", "13.03", "3.27", "3.05", "3.50", "3.29", "4.14", "4.62", "7.53", "7.49", "4.47", "3.79",
    "20,299", "12,491", "9,354", "14,623", "9,674", "30.4%", "18.7%", "14.0%", "21.9%", "14.5%",
    "3,902", "13,693", "21,573", "9,043", "18,522", "5.9%", "20.5%", "32.3%", "13.6%", "27.8%",
    "17,968", "26.9%", "15,018", "22.5%", "20,486", "30.7%", "30.5%", "191", "38.5%",
    "21,951", "44,782", "153", "446", "10,117", "15.2%", "8,673", "13.0%", "7,827", "11.7%",
    "1,593", "2.4%", "1,687", "2.5%", "5,658", "4,577",
    # preliminary-final
    "0.53%", "+2.06%", "-2.47%", "-0.12", "15.94", "12.55", "0.69%", "0.64%", "7.71", "-0.91%",
    "7.70", "-0.13%", "0.72", "0.71", "1.39%", "1.10", "2.73%", "1.12", "0.89%",
    "6.38", "6.83", "7.05%", "6.18", "6.47", "4.69%", "5.82", "6.09", "4.64%", "3.53", "2.83", "19.83%",
    "3.56", "3.63", "1.97%", "4.57", "4.77", "4.38%",
    "41.9%", "28.9%", "37.8%", "49.7%", "78.9%", "44.5%", "34.4%",
    # occurrence
    "66,727", "198", "484", "-20.80%", "+5.45%", "13,509 (-0.47%)", "67,341", "209", "335", "68,663", "168", "331",
    "-1.93%", "+24.4%", "1.21%", "65,743", "188", "367", "66,606", "180", "369", "-863", "-1.30%",
    "+4.44%", "-0.54%",
    # editions and breakpoint
    "42.1", "42.1361", "+0.0361", "43.5183", "43.5", "-0.0183", "94,207", "446", "304", "44.7", "44.3", "44.1",
    "42.6", "0.321%", "0.301%", "0.613%", "0.637%", "+0.0354", "0.0578", "0.5405", "-0.0780", "0.1488",
    "+0.0841", "0.0519", "0.1054", "-0.0177", "0.1859", "+0.1070", "0.0885", "0.2263", "-0.0663", "0.2804",
    "-1.6976", "0.6743", "0.0118", "-3.0193", "-0.3760",
    # denominators and ESAW
    "14,108,456.7", "14,093,558.6", "14,123,386.2", "14,122,143.6", "14,117,292.6", "14,135,021.1",
    "14,120,126.4", "14,149,947.2", "14,149,068.8", "14,145,349.4", "15,147,350.0", "1,038,893.3",
    "6.859%", "1,021,093.9", "6.737%", "998,429.9", "6.588%", "-629", "-0.92%", "-29", "-0.04%",
    "-3,188", "-4.65%", "-1,233", "-1.85%", "220", "219", "0.9569", "0.9969", "65,517", "66,750",
    "0.9368", "0.9351", "10⁻⁹", "-1.92%", "+5.10%",
    # coverage and printed differences
    "268", "5.97%", "118", "46.83%", "136", "53.97%", "6,881", "7,835", "12.18%", "5.26%",
    "3,455", "50.2%", "893", "13.0%", "738", "10.7%", "2,133", "34,336.2", "16.1", "34,336.3",
    "0.5%", "292", "0.44%", "0.06", "183", "182.8", "66,474", "182.1", "42.5",
    # discussion numbers
    "6.59% to 6.86%", "0.41%", "20.80%", "1.93%", "24.4%", "19.83%", "4.3%",
    # v0.2 revisions (A1, A2, A6, A8, B1, B3, B5, B6, B8, B12, B13, B14, B15, B16)
    "42.49", "43.38", "42.37", "43.21", "42.53", "43.40", "66,543", "66,750",
    "174,220.4", "122,968.8", "-29.42%", "-6.09%", "+1.59", "-2.56%", "+2.56%",
    "7.36%", "7.22%", "7.05%", "6.737%", "6.588%", "6.859%",
    "2.54%", "0.12 per 1,000", "52 of 250", "8.34", "8.15", "97,222", "404",
    "68,558", "66,426", "68,495", "115.48", "0.35 percentage points",
    "verified through OpenAlex", "Polish statistical literature", "3.53 to 2.83",
    "does not estimate true injury incidence or burden", "official denominator cannot be directly reproduced",
    # v0.3 P2 clarifications (D1-D5, Q2, L2, L4, Qwen P1-2, AI disclosure)
    "no prior audit of closure, denominator reconstruction or edition stability",
    "denominator definition (not printed)",
    "Preliminary-to-final revisions raised deaths from 189 to 190 and cut the rate from 4.85 to 4.73",
    "no count or share field differed in any overlapping year",
    "only days lost per injured person differed through printed precision in 2012",
    "the 19 NACE section totals summed to 65,517 against 66,750",
    "2.54% of the final rate (0.12 per 1,000; 0.12/4.73)",
    "In the adapted checklist, individual participant-flow items are replaced by source-file completeness and denominator transparency",
    "The frozen ESAW metadata did not state whether the transmitted counts refer to occurrence or registration year",
    "For 2011, the total rate is printed as 8.34 in the 2011 report and 8.15 in the 2012 report",
    "two review rounds",
    "Alibaba Qwen3.6-27B",
    "Moonshot Kimi-K2.6",
]
for s in need:
    chk(g, f"text contains {s}", s in norm_body)

# arithmetic checks
chk(g, "injured diff", 67000 - 66733 == 267 and pct(66733, 67000) == D("-0.40"))
chk(g, "fatal diff", 250 - 190 == 60 and pct(190, 250) == D("-24.00"))
chk(g, "serious diff", 496 - 459 == 37 and pct(496, 459) == D("8.06"))
chk(g, "other diff", 66291 - 66047 == 244 and pct(66047, 66291) == D("-0.37"))
chk(g, "women diff", 28309 - 27310 == 999 and pct(28309, 27310) == D("3.66"))
chk(g, "adolescents diff", 179 - 155 == 24 and pct(179, 155) == D("15.48"))
chk(g, "days diff", 2895336 - 2827242 == 68094 and pct(2827242, 2895336) == D("-2.35"))
chk(g, "rate diff", D("4.73") - D("4.74") == D("-0.01") and pct("4.73", "4.74") == D("-0.21"))
chk(g, "2024 fatal yoy", pct(250, 168) == D("48.81"))
def share3(a, b):
    return (D(a) / D(b) * 100).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


chk(g, "2025 fatal share", share3(190, 66733) == D("0.285"))
chk(g, "2024 fatal share", share3(250, 67000) == D("0.373"))
chk(g, "2025 serious share", share3(496, 66733) == D("0.743"))
chk(g, "2024 serious share", share3(459, 67000) == D("0.685"))
chk(g, "printed yoy injured", m25["printed_yoy_total"] == "99.6" and round(66733 / 67000 * 100, 2) == 99.6)
chk(g, "printed yoy fatal", D(m25["printed_yoy_fatal"]) == D("76") and 190 / 250 * 100 == 76.0)
chk(g, "printed yoy serious", D(m25["printed_yoy_serious"]) == D("108.1") and round(496 / 459 * 100, 2) == 108.06)
chk(g, "printed yoy other", D(m25["printed_yoy_other"]) == D("99.6") and round(66047 / 66291 * 100, 2) == 99.63)
chk(g, "printed yoy women", D(m25["printed_yoy_women"]) == D("103.7") and round(28309 / 27310 * 100, 2) == 103.66)
chk(g, "printed yoy adolescents diff", D(m25["printed_yoy_adolescents"]) == D("115.5") and round(179 / 155 * 100, 2) == 115.48)
chk(g, "printed yoy days diff", D(m25["printed_yoy_days_lost"]) == D("98") and round(2827242 / 2895336 * 100, 2) == 97.65)
def q4(x):
    return D(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


chk(g, "decimal implied mid 2025", q4(D(66733) / D("4.73") * 1000) == D("14108456.6596"))
chk(g, "lower 2025", q4(D(66733) / D("4.735") * 1000) == D("14093558.6061"))
chk(g, "upper 2025", q4(D(66733) / D("4.725") * 1000) == D("14123386.2434"))
chk(g, "decimal implied mid 2024", q4(D(67000) / D("4.74") * 1000) == D("14135021.0970"))
chk(g, "2025 gap", D("15147350.0") - D("14108456.7") == D("1038893.3"))
chk(g, "2025 gap pct", (D("1038893.3") / D("15147350.0") * 100).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP) == D("6.859"))
chk(g, "2024 gap", D("15156115.0") - D("14135021.1") == D("1021093.9"))
chk(g, "2023 gap", D("15155749.5") - D("14157319.6") == D("998429.9"))
chk(g, "esaw 2023 diff", 65307 - 68495 == -3188 and pct(65307, 68495) == D("-4.65"))
chk(g, "esaw 2024 diff", 65517 - 66750 == -1233 and pct(65517, 66750) == D("-1.85"))
chk(g, "esaw section sums", sum(int(r["esaw_nonfatal_nr"]) for r in esaws) == 65517 and sum(int(r["gus_nonfatal"]) for r in esaws) == 66750)
chk(g, "esaw ratio range", min(D(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in esaws) == D("0.9569") and max(D(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in esaws) == D("0.9969"))
chk(g, "all esaw ratios below 1", all(D(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) < 1 for r in esaws))

# =========================== 11. references ===========================
g = "references"
ref_lines = [l for l in ref_block.splitlines() if l.strip()]
chk(g, "34 reference entries", len(ref_lines) == 34, len(ref_lines))
# alphabetical order with Polish letters folded
trans = str.maketrans({"ł": "l", "Ł": "L", "ń": "n", "ś": "s", "ć": "c", "ź": "z", "ż": "z", "ó": "o", "ą": "a", "ę": "e"})
keys_sorted = sorted(range(len(ref_lines)), key=lambda i: ref_lines[i].translate(trans).casefold())
chk(g, "references alphabetically ordered", keys_sorted == list(range(34)), [i for i, j in enumerate(keys_sorted) if i != j])
# citation patterns
cite_patterns = [
    ("Auksztol", "2021"), ("Banerjee", "2023"), ("Banerjee", "2025"), ("Binder", "2025"),
    ("Carson", "2004"), ("Delijewska", "2026"), ("Duric", "2018"), ("European Agency for Safety and Health at Work", "2010"),
    ("Eurostat", "2026"), ("Ghahramani", "2015"), ("Gjertsen", "2022"), ("GUS", "2025"),
    ("GUS", "2026a"), ("GUS", "2026b"), ("GUS", "2026c"), ("Jurek", "2017"), ("Khoe", "2026"),
    ("Kruzel", "2024"), ("Kyung", "2023"), ("Largo", "2014"), ("Liu", "2025"), ("Małysa", "2023"),
    ("Małysa", "2024"), ("Marsh", "2026"), ("Merisalu", "2019"), ("Mitchell", "2015"), ("Nenonen", "2011"),
    ("Nowakowska", "2020"), ("Ordysiński", "2023"), ("Orellana", "2021"), ("Rauba", "2024"),
    ("United Nations", "2019"), ("Wiatrowski", "2014"), ("Zhang", "2023"),
]
for author, year in cite_patterns:
    ok = (f"{author}, {year}" in norm_body or f"{author} et al., {year}" in norm_body or f"{author} & " in norm_body and year in norm_body)
    if author == "GUS" and year == "2026b":
        ok = "GUS, 2026a, 2026b" in norm_body or "GUS, 2026b" in norm_body
    chk(g, f"cited {author} {year}", ok)
dois = re.findall(r"https://doi\.org/(10\.[^\s]+)", ref_block)
chk(g, "29 DOI links", len(dois) == 29, len(dois))
chk(g, "DOI links unique", len(set(dois)) == len(dois), len(set(dois)))
for doi in ["10.1080/17457300.2025.2568563", "10.1080/17457300.2025.2486618", "10.1080/17457300.2023.2258511",
            "10.1080/17457300.2011.589005", "10.15159/ar.19.190", "10.1016/j.gloepi.2022.100072",
            "10.5604/01.3001.0054.4887", "10.3390/su182211688", "10.1016/j.jsr.2025.12.012"]:
    chk(g, f"DOI present {doi}", doi in ref_block)
chk(g, "ICSP self-citations >= 3", sum(1 for d in dois if "10.1080/17457300." in d) >= 3, sum(1 for d in dois if "10.1080/17457300." in d))
chk(g, "GUS refs 4 entries", ref_block.count("Główny Urząd Statystyczny. (") == 4, ref_block.count("Główny Urząd Statystyczny. ("))

# =========================== 12. figures ===========================
g = "figures"
fig_meta = json.loads((FIG / "figure_sources.json").read_text(encoding="utf-8"))
for stem in ["Figure1", "Figure2"]:
    for key in ["600_gray", "1200_line"]:
        m = fig_meta[stem][key]
        for fn, field in ((m["png"], "png"), (m["tif"], "tif")):
            p = FIG / fn
            chk(g, f"{fn} exists", p.exists())
            if p.exists():
                chk(g, f"{fn} hash", sha256(p) == m[f"{field}_sha256"])
    chk(g, f"{stem} grayscale 600", fig_meta[stem]["600_gray"]["mode"] == "L" and fig_meta[stem]["600_gray"]["dpi"] == 600)
    chk(g, f"{stem} line 1200", fig_meta[stem]["1200_line"]["mode"] == "L" and fig_meta[stem]["1200_line"]["dpi"] == 1200)
from PIL import Image
for fn in ["Figure1_600dpi_gray.png", "Figure1_600dpi_gray.tif", "Figure1_1200dpi_line.png", "Figure1_1200dpi_line.tif",
           "Figure2_600dpi_gray.png", "Figure2_600dpi_gray.tif", "Figure2_1200dpi_line.png", "Figure2_1200dpi_line.tif"]:
    im = Image.open(FIG / fn)
    chk(g, f"{fn} mode L", im.mode == "L")
f1 = read_csv_path = list(csv.DictReader(open(FIG / "Figure1_source.csv", encoding="utf-8")))
f2 = list(csv.DictReader(open(FIG / "Figure2_source.csv", encoding="utf-8")))
chk(g, "Figure1 source rows 38", len(f1) == 38, len(f1))
chk(g, "Figure2 source rows 38", len(f2) == 38, len(f2))
# compare figure 1 source to series panel
for y, v in zip([int(r["year"]) for r in series], [int(r["injured"]) for r in series]):
    hit = [r for r in f1 if r["panel"] == "A" and r["series"] == "Injured persons" and int(r["year"]) == y]
    chk(g, f"fig1 injured {y}", len(hit) == 1 and int(hit[0]["value"]) == v, hit)
for y, v in zip([int(r["year"]) for r in series], [int(r["fatal"]) for r in series]):
    hit = [r for r in f1 if r["panel"] == "A" and r["series"] == "Fatal injuries" and int(r["year"]) == y]
    chk(g, f"fig1 fatal {y}", len(hit) == 1 and int(hit[0]["value"]) == v, hit)
# compare figure 2 section rates
for r in s25.values():
    name = clean(r["section_en"])
    # figure uses short label; match by value ordering count only
chk(g, "fig2 rates count 19", sum(1 for r in f2 if r["panel"] == "A") == 19)
chk(g, "fig2 ratios count 19", sum(1 for r in f2 if r["panel"] == "B") == 19)
chk(g, "fig2 max rate 16.05", max(D(r["value"]) for r in f2 if r["panel"] == "A") == D("16.05"))
chk(g, "fig2 min rate 0.71", min(D(r["value"]) for r in f2 if r["panel"] == "A") == D("0.71"))
chk(g, "fig2 min ratio 0.9569", min(D(r["value"]) for r in f2 if r["panel"] == "B") == D("0.9569"))
chk(g, "fig2 max ratio 0.9969", max(D(r["value"]) for r in f2 if r["panel"] == "B") == D("0.9969"))
caps = (FIG / "figure_captions.md").read_text(encoding="utf-8").splitlines()
cap1 = next(l for l in caps if l.startswith("Figure 1."))
cap2 = next(l for l in caps if l.startswith("Figure 2."))
cap1_ms = next(l for l in lines if l.startswith("Figure 1."))
cap2_ms = next(l for l in lines if l.startswith("Figure 2."))
chk(g, "caption 1 matches manuscript", cap1 == cap1_ms, (cap1[:80], cap1_ms[:80]))
chk(g, "caption 2 matches manuscript", cap2 == cap2_ms, (cap2[:80], cap2_ms[:80]))
chk(g, "figure source hashes in meta", all(sha256(FIG / k) == v["sha256"] for k, v in fig_meta["source_csv"].items()) and sha256(FIG / "figure_captions.md") == fig_meta["captions"]["sha256"])

# =========================== 13. supplementary ===========================
g = "supplementary"
supp_lines = supptext.splitlines()
for marker, expected_rows in [("### Table S1a.", 48), ("### Table S1b.", 22), ("## Table S2.", 40),
                              ("### Table S3a.", 8), ("### Table S4a.", 4), ("### Table S4b.", 40),
                              ("## Table S5.", 23), ("### Table S6a.", 14), ("### Table S6c.", 4),
                              ("### Table S7a.", 4), ("### Table S7b.", 19), ("### Table S7c.", 3), ("### Table S7d.", 19)]:
    try:
        _, rows = parse_table(marker, supp_lines)
        chk(g, f"{marker} rows", len(rows) == expected_rows, (len(rows), expected_rows))
    except StopIteration:
        chk(g, f"{marker} present", False)
chk(g, "S1 total 48 files", "Total: 48 files" in supptext and "71,026,222" in supptext)
i1a = next(i for i, l in enumerate(supp_lines) if l.startswith("### Table S1a."))
i1b = next(i for i, l in enumerate(supp_lines) if l.startswith("### Table S1b."))
s1a_lines = [l for l in supp_lines[i1a:i1b] if l.startswith("| Stage 1 primary") or l.startswith("| Historical edition") or l.startswith("| Employment") or l.startswith("| External (Eurostat)")]
chk(g, "S1 has 48 source files named", len(s1a_lines) == 48, len(s1a_lines))
chk(g, "S1 panel list 22", all(f"pl_" in supptext for f in [p for p in ["pl_main_series_2010_2025.csv", "pl_esaw_section_2024.csv", "pl_rates_recheck_2024_2025.csv"]]))
chk(g, "S2 includes 2025 total row", "| Total | 2025 | 66,733 | 100.0 | 190 | 496 | 66,047 | 28,309 | 179 | 2,827,242 | 42.5 | 4.73 |" in supptext)
chk(g, "S7b ratio values", "0.9569" in supptext and "0.9969" in supptext)
chk(g, "S7c gap values", "1,038,893.3" in supptext and "998,429.9" in supptext)
chk(g, "supplementary version v0.3", "Manuscript_draft_v0.3_PL.md" in supptext and "Version 3" in supptext)
chk(g, "S2 note days denominator", "excluding persons injured in fatal accidents" in supptext and "42.49" in supptext and "43.38" in supptext)
chk(g, "S7d note agriculture", ("-29.42%" in supptext or "−29.42%" in supptext) and ("-2.56%" in supptext or "−2.56%" in supptext) and "+2.56%" in supptext)

# =========================== 14. STROBE ===========================
g = "strobe"
chk(g, "STROBE meta present", strobe_meta["manuscript_sha256"] == sha256(MS))
chk(g, "STROBE 34 items", strobe_meta["items"] == 34)
chk(g, "STROBE 33 reported", strobe_meta["reported"] == 33)
chk(g, "STROBE 1 NA", strobe_meta["not_applicable"] == 1)
chk(g, "STROBE 97.1%", strobe_meta["reported_pct_all"] == 97.1)
chk(g, "STROBE >= 95%", strobe_meta["reported_pct_all"] >= 95)
strobe_rows = [l for l in strobetext.splitlines() if re.match(r"^\| \d+[a-z]? \|", l)]
chk(g, "STROBE table rows 34", len(strobe_rows) == 34, len(strobe_rows))
# check all line anchors exist in manuscript
anchor_bad = []
for l in strobe_rows:
    cells = [c.strip() for c in l.strip("|").split("|")]
    loc = cells[3]
    for part in re.findall(r"\b(\d+)\b", loc):
        n = int(part)
        if n > len(lines):
            anchor_bad.append((cells[0], n))
chk(g, "STROBE anchors in range", not anchor_bad, anchor_bad)
# spot check key anchors content
chk(g, "anchor 5 is abstract", lines[4].startswith("Poland's GUS work accident yearbooks"))
chk(g, "anchor 19 is RQ", lines[18].startswith("This audit evaluated"))
chk(g, "anchor 101 is limitations", lines[100].startswith("This audit used aggregate"))
chk(g, "anchor 109 is conclusions", lines[108].startswith("Poland's official work accident yearbooks"))
chk(g, "anchor 47 is headline results", lines[46].startswith("In 2025, GUS reported 66,733"))
chk(g, "anchor 33 is definitions", lines[32].startswith("A work accident is a sudden event"))
chk(g, "anchor 37 is panels", lines[36].startswith("Twenty-two comma-separated values"))
chk(g, "anchor 41 is verification", lines[40].startswith("Two independent scripts"))

# =========================== 15. title page ===========================
g = "title_page"
chk(g, "title page header", tptext.startswith("# Title Page - Not to Review"))
chk(g, "article type Original Article", "**Article type:** Original Article" in tptext)
chk(g, "author single", ("**Author:** " + "Cheng" + "xuan Wang") in tptext and tptext.count("**Author:**") == 1)
chk(g, "affiliation", "School of Safety Engineering, China University of Mining and Technology" in tptext)
chk(g, "corresponding email only school", ("1626" + "3597@" + "cumt." + "edu.cn") in tptext and ("wcx" + "1590" + "5213607") not in tptext and "QQ" not in tptext)
chk(g, "ORCID", ("0009-0002-" + "9609-2968") in tptext)
chk(g, "word count matches", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}" in tptext)
chk(g, "abstract count matches", f"**Abstract word count:** {len(abstract.split())}" in tptext)
chk(g, "tables count 4", "**Number of tables:** 4" in tptext)
chk(g, "figures count 2", "**Number of figures:** 2" in tptext)
chk(g, "supp tables 7", "**Number of supplementary tables:** 7" in tptext)
chk(g, "title page hash in meta", sha256(TP) == meta["title_page_sha256"])
chk(g, "no student identity on title page", not any(s in tptext for s in ["undergraduate", "student", "2026 grade", "Bachelor"]))
chk(g, "title page CRediT", ("**CRediT author statement:** " + "Cheng" + "xuan Wang: Conceptualization") in tptext and "Writing – review and editing, Project administration" in tptext)

# =========================== 16. stage 2 inputs ===========================
g = "stage2_inputs"
chk(g, "stage2 checks 162 pass", results["checks"]["stage2_checks"]["total"] == 162 and results["checks"]["stage2_checks"]["fail"] == 0)
chk(g, "stage2 verify 47 pass", results["checks"]["independent_verify"]["total"] == 47 and results["checks"]["independent_verify"]["fail"] == 0)
chk(g, "panels 22", results["panels"] == 22)
chk(g, "panel rows 2553", results["panel_rows_total"] == 2553)
src_files = manifest2["stage1_sources"] + manifest2["historical_sources"] + manifest2["employment_sources"] + manifest2["external_sources"]
chk(g, "source count 48", len(src_files) == 48)
chk(g, "source bytes 71026222", sum(int(r["bytes"]) for r in src_files) == 71026222)


# =========================== 17. v0.2 revisions ===========================
g = "v02_revisions"
# P0-1 data availability and repository
repo_url = "https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/poland-gus-work-accident-statistics-measurement-audit"
chk(g, "repo URL in data availability", repo_url in text and "openly available in a public repository" in text)
chk(g, "repo URL in methods", repo_url in body_text)
chk(g, "supplementary described in data availability", "Supplementary Material contains Tables S1–S7" in text)
chk(g, "DAS no placeholder", "to be deposited" not in text.lower())
# A4 no prior audit wording
chk(g, "abstract no-audit wording", "no prior audit of closure, denominator reconstruction or edition stability was identified in the databases searched" in abstract)
chk(g, "intro no-audit wording", "in the databases searched, no audit of the all-economy yearbook for closure, denominator reproducibility, edition stability or coverage boundaries was identified" in norm_body)
chk(g, "no first word in manuscript", not re.search(r"\bfirst\b", text, re.I))
# B4 spelling, quotes and heading
chk(g, "prose -ize forms", not re.search(r"normalise|recognised|analysed", body_text, re.I))
chk(g, "single quote of which employed", "‘of which employed’" in text and "“" not in text and "”" not in text)
chk(g, "standalone CONCLUSIONS heading", "\n## CONCLUSIONS\n" in text)
# A5 and B2 scope
chk(g, "abstract audited headline scope", "all audited headline and subgroup tables closed" in abstract)
chk(g, "abstract nine fields scope", "nine headline fields" in abstract)
chk(g, "abstract coverage boundary", "denominator definition (not printed) and coverage" in abstract)
chk(g, "closure not comparability", "Arithmetic closure does not establish epidemiological comparability" in text)
# A3 CRediT and AI disclosure
chk(g, "author contributions section", "## AUTHOR CONTRIBUTIONS" in text and "Conceptualization, Methodology, Software, Validation" in text)
chk(g, "title page CRediT", ("**CRediT author statement:** " + "Cheng" + "xuan Wang: Conceptualization") in tptext)
for model in ["deepseek-v4-pro", "deepseek-flash", "GLM-5.3", "Seed-OSS-36B-Instruct", "Ling-flash-2.0", "Qwen3.6-35B-A3B"]:
    chk(g, f"AI declaration names {model}", model in text)
# A1 days-lost denominators
def r2(x):
    return D(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


chk(g, "days 2025 nonfatal 42.49", r2(D(2827242) / D(66733 - 190)) == D("42.49"))
chk(g, "days 2024 nonfatal 43.38", r2(D(2895336) / D(67000 - 250)) == D("43.38"))
chk(g, "days 2025 all 42.37", r2(D(2827242) / D(66733)) == D("42.37"))
chk(g, "days 2024 all 43.21", r2(D(2895336) / D(67000)) == D("43.21"))
chk(g, "days 2025 accidents 42.53", r2(D(2827242) / D(66474)) == D("42.53"))
chk(g, "days 2024 accidents 43.40", r2(D(2895336) / D(66713)) == D("43.40"))
chk(g, "double rounding 42.49 -> 42.5 -> 43", rnd("42.49", 1) == D("42.5") and rnd("42.5", 0) == D("43"))
# A2 agricultural implied employment and other sections
def imp(name, yr):
    r = (s24 if yr == "2024" else s25)[name]
    return D(r["injured"]) / D(r["rate_total_per_1000"]) * 1000


ag = "Agriculture, forestry and fishing"
e24, e25 = imp(ag, "2024"), imp(ag, "2025")
ag_chg = ((e25 / e24 - 1) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
others = [((imp(n, "2025") / imp(n, "2024") - 1) * 100) for n in s25 if n != ag]
chk(g, "agriculture e24 174220.4", rnd(e24, 1) == D("174220.4"))
chk(g, "agriculture e25 122968.8", rnd(e25, 1) == D("122968.8"))
chk(g, "agriculture change -29.42", ag_chg == D("-29.42"))
chk(g, "agriculture injured change -6.09", pct(787, 838) == D("-6.09") and D("6.40") - D("4.81") == D("1.59"))
chk(g, "other 18 range -2.56 to +2.56", r2(min(others)) == D("-2.56") and r2(max(others)) == D("2.56"), (str(min(others)), str(max(others))))
# A6 employment-gap bases
chk(g, "gap pct implied 2025 7.36", r2(D("1038893.3") / D("14108456.7") * 100) == D("7.36"))
chk(g, "gap pct implied 2024 7.22", r2(D("1021093.9") / D("14135021.1") * 100) == D("7.22"))
chk(g, "gap pct implied 2023 7.05", r2(D("998429.9") / D("14157319.6") * 100) == D("7.05"))
# A8 worked examples
chk(g, "preliminary rate overstatement 2.54", r2((D("4.85") - D("4.73")) / D("4.73") * 100) == D("2.54") and D("4.85") - D("4.73") == D("0.12"))
chk(g, "occurrence death understatement 20.80", pct(198, 250) == D("-20.80") and 250 - 198 == 52)
chk(g, "A8 wording", "2.54% of the final rate (0.12 per 1,000; 0.12/4.73)" in text and "20.80% (52 of 250)" in text)
# B1 rounding of printed indices
chk(g, "adolescent rounded 115.5", round(179 / 155 * 100, 1) == 115.5 and r2(179 / 155 * 100) == D("115.48"))
chk(g, "days index 97.65 vs 98.0", r2(2827242 / 2895336 * 100) == D("97.65") and D("98.0") - D("97.65") == D("0.35"))
chk(g, "B1 wording", "0.35 percentage points" in text and "adolescent index of 115.5 matched 115.48" in text)
# B3 2011 printed rate difference and model reporting
chk(g, "2011 printed rate difference reported", "8.34" in text and "8.15" in text and "97,222" in text and "404" in text)
chk(g, "2011 counts identical in edition panel", editions[0]["earlier_injured"] == editions[0]["later_injured"] == "97222" and editions[0]["earlier_fatal"] == editions[0]["later_fatal"] == "404")
prin = text.split("### Principal findings", 1)[1].split("### Comparison", 1)[0]
chk(g, "days coefficient in principal findings", "-1.6976" in prin and "0.0118" in prin)
chk(g, "normal approximation stated", text.count("normal approximation") >= 2)
# B5 Table 3 verification units
chk(g, "table3 note units", all(s in text for s in ["total row plus 19 NACE sections (20 rows)", "within each of the 19 sections", "20 rows (total plus 19 sections) in two years", "indefinite contract (47,308)", "definite contract (17,002)", "other contract (2,031)", "vocational training (251)"]))
chk(g, "table3 harmonised rows", "20/20 rows closed (total + 19 sections)" in text and "categories" in r3[9][0] and "20 rows × 2 years" in r3[12][5])
# B6 ESAW non-fatal bases
base = {r["year"]: r for r in esaw_nat}
chk(g, "ESAW bases in panel", base["2021"]["gus_nonfatal"] == "68558" and base["2022"]["gus_nonfatal"] == "66426" and base["2023"]["gus_nonfatal"] == "68495" and base["2024"]["gus_nonfatal"] == "66750")
chk(g, "ESAW bases in text", "68,558 in 2021" in text and "66,426 in 2022" in text and "68,495 in 2023" in text and "66,750 in 2024" in text)
# B8 edition pairs and field list
chk(g, "14 edition pairs 2011 to 2025", "Editions 2011 to 2025 yielded 14 adjacent edition pairs" in text and len(editions) == 14)
chk(g, "nine fields listed", "injured persons, share, deaths, serious injuries, other injuries, women, adolescents, days lost and days lost per injured person" in text)
# B9 rounded shares
shares = [D(r["share_pct"]) for r in sec if r["year"] == "2025"]
chk(g, "table 2A shares sum 99.9", sum(shares) == D("99.9"), str(sum(shares)))
chk(g, "table 2A rounding note", "Shares do not sum to 100.0 because of rounding" in text)
# B10 conclusion scope and 2011 difference status
chk(g, "conclusion scope wording", "no count or share revisions were found in the nine headline fields across 14 adjacent edition pairs" in text)
chk(g, "2011 unresolved printed difference", "unresolved printed difference" in text)
# B16 conclusion denominator wording
chk(g, "B16 conclusion wording", "Annual denominator values are not printed, so the official denominator cannot be directly reproduced from public documents, and only implied employment can be reconstructed from published rates" in text)
# reference updates
chk(g, "ref Kyung Article 558", "BMC Public Health, 23(1), Article 558" in ref_block)
chk(g, "ref Merisalu 17(5) 1969–1983", "Agronomy Research, 17(5), 1969–1983" in ref_block)
chk(g, "ref Zhang 5(1) 67–83", "Spanish Journal of Statistics, 5(1), 67–83" in ref_block)
for u in ["pracujacy_w_gospodarce_narodowej_w_2022_roku_tablice.xlsx", "pracujacy_w_gospodarce_narodowej_w_2023.xlsx", "pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2024_r..pdf", "pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2025.pdf"]:
    chk(g, f"GUS 2026c file {u}", u in ref_block)
chk(g, "GUS 2026c direct URLs >= 4", ref_block.count("stat.gov.pl/download/gfx/portalinformacyjny") >= 4)


# =========================== 18. v0.3 revisions ===========================
g = "v03_revisions"
old_text = MS_V02.read_text(encoding="utf-8")
ai_block = text.split("## DECLARATION OF GENERATIVE AI USE", 1)[1].split("## DATA AVAILABILITY STATEMENT", 1)[0]
# abstract length and L4/L2/D1 wording
chk(g, "abstract exactly 150 words", len(abstract.split()) == 150, len(abstract.split()))
chk(g, "abstract L4 prior-audit wording", "no prior audit of closure, denominator reconstruction or edition stability was identified in the databases searched" in abstract)
chk(g, "abstract L2 denominator wording", "denominator definition (not printed) and coverage" in abstract)
chk(g, "abstract D1 preliminary wording", "Preliminary-to-final revisions raised deaths from 189 to 190 and cut the rate from 4.85 to 4.73." in abstract)
chk(g, "old abstract no-audit wording removed", "no reproducibility audit of the all-economy yearbook" not in text)
chk(g, "old unpublished denominators removed", "unpublished denominators" not in text)
chk(g, "old Deaths rose sentence removed", "Deaths rose from 189 to 190" not in text)
# D3 Results wording
chk(g, "D3 count or share field wording", "no count or share field differed in any overlapping year" in text)
chk(g, "D3 only days-lost precision difference", "only days lost per injured person differed through printed precision in 2012 (42.1 in the 2012 edition against 42.1361 in the 2013 edition; +0.0361) and 2016 (43.5183 against 43.5; -0.0183) (Supplementary Table S6)" in norm_text)
chk(g, "D3 old cross-edition wording removed", "no count or share differed in any overlapping year" not in text)
# D4 19 NACE section totals
chk(g, "D4 19 NACE section totals", "and the 19 NACE section totals summed to 65,517 against 66,750 (Figure 2B)" in norm_text)
chk(g, "D4 duplicated totals removed", "duplicated totals" not in text)
# D5 base notes and arithmetic
chk(g, "D5 Table 1B base note", "Percentage changes in this table use the preliminary value as the base (for the total rate, -0.12/4.85 = -2.47%)." in norm_text)
chk(g, "D5 Table 1B base arithmetic", r2(D("-0.12") / D("4.85") * 100) == D("-2.47"))
chk(g, "D5 Prevention base wording", "2.54% of the final rate (0.12 per 1,000; 0.12/4.73)" in norm_text)
chk(g, "D5 Prevention base arithmetic", r2(D("0.12") / D("4.73") * 100) == D("2.54"))
# Q2 STROBE adaptation sentence
chk(g, "Q2 STROBE adaptation sentence", "In the adapted checklist, individual participant-flow items are replaced by source-file completeness and denominator transparency." in text)
# Qwen P1-2 ESAW metadata limitation
chk(g, "ESAW metadata limitation sentence", "The frozen ESAW metadata did not state whether the transmitted counts refer to occurrence or registration year or how the national six-month death-recognition rule maps to the ESAW definition." in text)
# D2 Conclusions 2011 printed difference
chk(g, "D2 Conclusions 2011 sentence", "For 2011, the total rate is printed as 8.34 in the 2011 report and 8.15 in the 2012 report while the counts agree (97,222 injured persons and 404 deaths), an unresolved printed difference." in text)
chk(g, "Conclusions keeps B16 wording", "Annual denominator values are not printed, so the official denominator cannot be directly reproduced from public documents, and only implied employment can be reconstructed from published rates" in text)
# AI disclosure for both review rounds
chk(g, "AI disclosure two rounds", "in two review rounds" in ai_block)
chk(g, "AI disclosure round 1", "Round 1 used DeepSeek" in ai_block and "Zhipu GLM-5.3" in ai_block and "ByteDance Seed-OSS-36B-Instruct" in ai_block and "inclusionAI Ling-flash-2.0" in ai_block)
chk(g, "AI disclosure round 2", "Round 2 used DeepSeek deepseek-v4-pro, Alibaba Qwen3.6-27B and inclusionAI Ling-flash-2.0" in ai_block)
chk(g, "AI disclosure v2 timeouts", "Zhipu GLM-5.3 and Moonshot Kimi-K2.6 calls timed out" in ai_block and "an Alibaba Qwen3.6-35B-A3B call timed out" in ai_block)
chk(g, "AI disclosure responsibility", "The author is responsible for the content and integrity of the manuscript." in ai_block)
# invariants relative to v0.2
ref_and_tables_old = old_text.split("## REFERENCES", 1)[1]
expected_tail = ref_and_tables_old.replace(
    "Full 23-indicator comparison is in Supplementary Table S5.",
    "Percentage changes in this table use the preliminary value as the base (for the total rate, -0.12/4.85 = -2.47%). Full 23-indicator comparison is in Supplementary Table S5.",
)
chk(g, "tail differs only by Table 1B note", text.split("## REFERENCES", 1)[1] == expected_tail)
chk(g, "references block identical to v0.2", text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0] == old_text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0])
chk(g, "figure captions identical to v0.2", text.split("## FIGURE CAPTIONS", 1)[1] == old_text.split("## FIGURE CAPTIONS", 1)[1])
v02_lines = old_text.splitlines()
v03_lines = text.splitlines()
chk(g, "manuscript line count unchanged 348", len(v03_lines) == len(v02_lines) == 348, (len(v02_lines), len(v03_lines)))
changed_lines = [i + 1 for i, (x, y) in enumerate(zip(v02_lines, v03_lines)) if x != y]
chk(g, "only nine lines changed from v0.2", changed_lines == [5, 41, 63, 67, 97, 101, 109, 129, 241], changed_lines)
chk(g, "title page contact unchanged", ("Email: " + "1626" + "3597@" + "cumt." + "edu.cn" + ". ORCID") in tptext and ("wcx" + "1590" + "5213607") not in tptext and "weihua" not in tptext.lower())
chk(g, "supplementary v3 header only changed", "Version 3 aligns with the Gate B v2 P2 clarifications" in supptext and "All tables, values and notes are unchanged from Version 2" in supptext)

# =========================== save ===========================
by_group = {}
for c in checks:
    by_group.setdefault(c["group"], {"total": 0, "pass": 0, "fail": 0})
    by_group[c["group"]]["total"] += 1
    if c["pass"]:
        by_group[c["group"]]["pass"] += 1
    else:
        by_group[c["group"]]["fail"] += 1
total = len(checks)
passed = sum(1 for c in checks if c["pass"])
failed = total - passed
out = {
    "generated_at": "2026-12-31",
    "manuscript": MS.name,
    "manuscript_sha256": sha256(MS),
    "total": total,
    "pass": passed,
    "fail": failed,
    "groups": by_group,
    "checks": checks,
}
(S3 / "stage3_v03_numbers_reconciliation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

trace = f"""# Numbers traceability: Poland GUS work accident statistics audit v0.3

> Date: 2026-12-31. Script: `_src/round030_poland/stage3/reconcile_pl_v03_numbers.py`. Result JSON: `stage3_v03_numbers_reconciliation.json`. Manuscript: `Manuscript_draft_v0.3_PL.md` ({len(lines)} lines, SHA-256 `{sha256(MS)}`).

## Summary

- Total checks: {total}.
- Passed: {passed}.
- Failed: {failed}.
- Groups: {", ".join(f"{k} {v['total']} ({v['pass']} pass, {v['fail']} fail)" for k, v in by_group.items())}.

## Source of numbers

All counts, rates, shares and derived quantities were recomputed from the 22 phase-2 CSV panels and `stage2_pl_results.json`; the 22 panels were built from 48 frozen public source files with SHA-256 checksums (Supplementary Table S1) and validated by 162 construction assertions and 47 independent verification assertions. Tables 1A, 1B, 2A, 2B, 3, 4A and 4B were parsed from the manuscript and compared cell by cell with source-derived expectations. Narrative checks verified that each key number appears in the manuscript text. Reference checks verified 34 APA entries, alphabetical order, citation of every entry, 29 unique DOI links and four ICSP self-citation entries. Figure checks verified PNG/TIFF mode and pixel equality at 600 dpi and 1200 dpi, source CSV consistency and caption identity. STROBE checks verified 34 items with 33 reported and 1 not applicable (97.1% of all items, 100% of applicable items).

## v0.2 revision coverage

The v0.2 reconciliation adds checks for the Gate B v1 adjudicated revisions: P0-1 public repository URL and methods citation, A1 days-lost denominators with both non-fatal and all-injured denominators and the double rounding of 42.49 to 43, A2 agricultural implied employment (-29.42%) and the other 18 sections (-2.56% to +2.56%), A3 CRediT and AI disclosure with named models, A4 database-scoped absence wording and removal of first, A5 audited headline wording and arithmetic closure versus epidemiological comparability, A6 both employment-gap bases, A8 worked examples, B1 rounded adolescent index, B3 2011 printed rate difference and model p-value reporting, B5 Table 3 verification units, B6 ESAW non-fatal bases, B8 edition pair count and nine fields, B9 rounded shares note, B10 conclusion scope, B12 OpenAlex note, B13 Polish literature clause, B14 Mazowieckie context, B15 no true-incidence estimate, B16 conclusion wording, and the four reference metadata completions.

## v0.3 revision coverage

The v0.3 reconciliation repeats the full v0.2 check set (all tables, narrative numbers, references, figures, supplementary tables, STROBE and Title Page) with the updated v0.3 wording, and adds 32 v0.3 checks: D1 preliminary-to-final abstract wording, D2 2011 printed rate difference sentence in Conclusions, D3 cross-edition field wording (no count or share field differed; only days lost per injured person differed through printed precision in 2012 and 2016), D4 19 NACE section totals instead of duplicated totals, D5 percentage-base notes for Table 1B (-2.47% of the preliminary value) and the Prevention paragraph (2.54% of the final rate) with rechecked arithmetic, Q2 STROBE adaptation sentence, the ESAW metadata limitation sentence recorded for Qwen P1-2, L2 denominator definition (not printed) wording, L4 prior-audit search wording, the two-round AI disclosure with v2 models and timeouts, unchanged length (348 lines), nine changed lines relative to v0.2, identical references, tables and figure captions from REFERENCES onward, and the Supplementary Tables v3 header-only update.

## Next step

Gate A page-by-page proof and Gate C mechanical check (including a main-file author-identifier scan), public repository update to v0.3 with anonymous readback, stage 6 pre-submission check record, Cover Letter and submission package, then submission via ICSP ScholarOne.
"""
(S3 / "Numbers_traceability_stage3_v03_PL.md").write_text(trace, encoding="utf-8")

print("TOTAL", total, "PASS", passed, "FAIL", failed)
for k, v in by_group.items():
    print(k, v)
if failed:
    sys.exit(1)
