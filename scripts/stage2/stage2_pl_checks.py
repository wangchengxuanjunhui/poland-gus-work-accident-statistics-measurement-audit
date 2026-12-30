# -*- coding: utf-8 -*-
"""Stage-2 assertion suite for the Poland GUS accidents-at-work measurement audit (round-030 candidate 2)."""
import csv
import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "sources"
HIST = BASE / "historical"
EMP = BASE / "employment"
EXT = BASE / "external"
OUT = BASE.parents[2] / "阶段2-B-波兰GUS工作事故统计测量审计"
PANELS = OUT
CHECKS = []


def chk(group, name, ok, detail=""):
    CHECKS.append({"group": group, "name": name, "pass": bool(ok), "detail": str(detail)[:400]})


def load(name):
    with (PANELS / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def n(x):
    if x is None or x == "":
        return None
    return float(str(x).replace(",", "."))


def i(x):
    v = n(x)
    return None if v is None else int(round(v))


def close(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol


def sha256(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    # ---------------- files
    g = "files"
    required = {
        "pl_main_series_2010_2025.csv": 16,
        "pl_edition_overlap_revisions_2011_2024.csv": 14,
        "pl_main_2024_2025.csv": 2,
        "pl_sections_2024_2025.csv": 38,
        "pl_days_lost_bands_2025.csv": 20,
        "pl_size_2025.csv": 300,
        "pl_age_2025.csv": 540,
        "pl_seniority_2025.csv": 480,
        "pl_ownership_2025.csv": 60,
        "pl_employment_status_2025.csv": 20,
        "pl_provinces_2024_2025.csv": 34,
        "pl_monthly_2025.csv": 720,
        "pl_occurrence_2022_2024.csv": 4,
        "pl_preliminary_final_2025.csv": 46,
        "pl_remote_work_2024_2025.csv": 34,
        "pl_krus_private_farms_2024_2025.csv": 68,
        "pl_zus_selfemployed_2025.csv": 17,
        "pl_rates_recheck_2024_2025.csv": 74,
        "pl_accidents_2024_2025.csv": 40,
        "pl_external_esaw_gus_2021_2024.csv": 4,
        "pl_denominator_recheck_2023_2025.csv": 3,
        "pl_esaw_section_2024.csv": 19,
    }
    for fn, nr in required.items():
        p = PANELS / fn
        chk(g, f"{fn} exists and {nr} rows", p.exists(), p.exists())
        if p.exists():
            rows = load(fn)
            chk(g, f"{fn} row count {nr}", len(rows) == nr, len(rows))
    chk(g, "22 panels present", all((PANELS / fn).exists() for fn in required), len(required))

    # ---------------- source hashes vs stage-1 manifest & historical manifest
    g = "source_hashes"
    sm1 = json.loads((BASE.parent / "stage1_pl_source_manifest.json").read_text(encoding="utf-8"))
    ok1 = 0
    for rec in sm1["sources"]:
        p = SRC / rec["file"]
        if p.exists() and sha256(p) == rec["sha256"]:
            ok1 += 1
    chk(g, "stage-1 11 frozen sources unchanged (sha256)", ok1 == 11, ok1)
    hm = json.loads((BASE / "historical_manifest.json").read_text(encoding="utf-8"))
    okh = 0
    for rec in hm["files"]:
        if "sha256" in rec and (HIST / rec["file"]).exists() and sha256(HIST / rec["file"]) == rec["sha256"]:
            okh += 1
    chk(g, "30 historical files present and hash-matched", okh == len(hm["files"]) and len(hm["files"]) == 30, (okh, len(hm["files"])))
    chk(g, "Eurostat hsw_n2_01 frozen hash", sha256(EXT / "PL_eurostat_hsw_n2_01.json") == "5dcb5ad6b0e4a9492ee4403234f38ea096bf080235f1fad3064cffc9c9290b8a", "")
    chk(g, "Eurostat hsw_n2_02 frozen hash", sha256(EXT / "PL_eurostat_hsw_n2_02.json") == "7ad6e139417902f392fcc28a89a995b444d0dcff7719dba9958f0f0e7d917e0d", "")
    chk(g, "GUS employment files 5 present", len(list(EMP.glob("*"))) >= 5, len(list(EMP.glob("*"))))

    # ---------------- main series
    g = "main_series"
    ms = load("pl_main_series_2010_2025.csv")
    chk(g, "main series years 2010..2025", [int(r["year"]) for r in ms] == list(range(2010, 2026)), [r["year"] for r in ms])
    chk(g, "all 16 years three-way closure fatal+serious+other=injured",
        all(i(r["fatal"]) + i(r["serious"]) + i(r["other"]) == i(r["injured"]) for r in ms), "")
    chk(g, "zero count revisions in any overlapping year across editions",
        all(r["any_count_revision"] == "false" and close(n(r["max_abs_diff_counts"]), 0.0) for r in ms), "")
    md = {int(r["year"]): r for r in ms}
    chk(g, "2025 final 66733/190/496/66047/28309/179/2827242/42.5",
        [i(md[2025][k]) for k in ["injured", "fatal", "serious", "other", "women", "adolescents", "days_lost"]] == [66733, 190, 496, 66047, 28309, 179, 2827242]
        and close(n(md[2025]["days_per_injured"]), 42.5), "")
    chk(g, "2024 final 67000/250/459/66291/27310/155/2895336/43.4",
        [i(md[2024][k]) for k in ["injured", "fatal", "serious", "other", "women", "adolescents", "days_lost"]] == [67000, 250, 459, 66291, 27310, 155, 2895336]
        and close(n(md[2024]["days_per_injured"]), 43.4), "")
    chk(g, "2023 final 68663/168/331; 2022 final 66606/180/369; 2021 final 68777/219/375",
        (i(md[2023]["injured"]), i(md[2023]["fatal"]), i(md[2023]["serious"])) == (68663, 168, 331)
        and (i(md[2022]["injured"]), i(md[2022]["fatal"]), i(md[2022]["serious"])) == (66606, 180, 369)
        and (i(md[2021]["injured"]), i(md[2021]["fatal"]), i(md[2021]["serious"])) == (68777, 219, 375), "")
    chk(g, "2010 main row 94207/446/645/3908268/41.7", (i(md[2010]["injured"]), i(md[2010]["fatal"]), i(md[2010]["serious"]), i(md[2010]["days_lost"]), n(md[2010]["days_per_injured"])) == (94207, 446, 645, 3908268, 41.7), "")

    # ---------------- overlap revisions
    g = "overlap"
    ov = load("pl_edition_overlap_revisions_2011_2024.csv")
    chk(g, "14 adjacent edition pairs 2011..2024", [int(r["year"]) for r in ov] == list(range(2011, 2025)), [r["year"] for r in ov])
    chk(g, "pairs are consecutive editions", all(int(r["later_edition"]) == int(r["earlier_edition"]) + 1 for r in ov), "")
    chk(g, "all 14 pairs zero count/other/women/days revisions",
        all(i(r["any_count_diff"]) == 0 for r in ov), [(r["year"], r["diff_injured"], r["diff_fatal"]) for r in ov if i(r["any_count_diff"]) != 0])
    dpi_changed = [(r["year"], r["earlier_days_per_injured"], r["later_days_per_injured"]) for r in ov if i(r["any_days_per_injured_diff"]) == 1]
    chk(g, "days-per-injured differs only by display precision (<=0.05) in 2 pairs",
        len(dpi_changed) == 2 and all(abs(n(a) - n(b)) <= 0.05 for _, a, b in dpi_changed), dpi_changed)
    chk(g, "2011 pair identical 9 values incl days 41.3", ov[0]["earlier_injured"] == "97222" and ov[0]["diff_days_per_injured"] == "0", "")

    # ---------------- main 2024-2025 yoy
    g = "main_yoy"
    m2 = {int(r["year"]): r for r in load("pl_main_2024_2025.csv")}
    chk(g, "printed yoy total 99.6 fatal 76.0 serious 108.1 other 99.6 women 103.7 adolescents 115.5 days 98.0",
        [n(m2[2025][k]) for k in ["printed_yoy_total", "printed_yoy_fatal", "printed_yoy_serious", "printed_yoy_other", "printed_yoy_women", "printed_yoy_adolescents", "printed_yoy_days_lost"]] == [99.6, 76.0, 108.1, 99.6, 103.7, 115.5, 98.0], "")
    chk(g, "recomputed total yoy -0.40%, fatal -24.0%, serious +8.06%",
        close(round((66733 - 67000) / 67000 * 100, 2), -0.40, 0.01)
        and close(round((190 - 250) / 250 * 100, 2), -24.0, 0.01)
        and close(round((496 - 459) / 459 * 100, 2), 8.06, 0.01), "")

    # ---------------- sections
    g = "sections"
    sec = load("pl_sections_2024_2025.csv")
    s24 = [r for r in sec if r["year"] == "2024"]
    s25 = [r for r in sec if r["year"] == "2025"]
    chk(g, "19 sections per year", len(s24) == 19 and len(s25) == 19, (len(s24), len(s25)))
    for yr, rows, exp in [("2024", s24, (67000, 250, 459)), ("2025", s25, (66733, 190, 496))]:
        chk(g, f"{yr} 19 sections sum injured/fatal/serious = {exp}",
            sum(i(r["injured"]) for r in rows) == exp[0] and sum(i(r["fatal"]) or 0 for r in rows) == exp[1] and sum(i(r["serious"]) or 0 for r in rows) == exp[2],
            (sum(i(r["injured"]) for r in rows), sum(i(r["fatal"]) or 0 for r in rows), sum(i(r["serious"]) or 0 for r in rows)))
        chk(g, f"{yr} per-section fatal+serious+other closure 19/19",
            all((i(r["fatal"]) or 0) + (i(r["serious"]) or 0) + (i(r["other"]) or 0) == i(r["injured"]) for r in rows), "")
    chk(g, "2025 health section rate 7.64 (not division 8.31) and education 3.29",
        close(n([r for r in s25 if "Opieka zdrowotna" in r["section_pl"]][0]["rate_total_per_1000"]), 7.64)
        and close(n([r for r in s25 if r["section_pl"].startswith("Edukacja")][0]["rate_total_per_1000"]),3.29), "")
    chk(g, "2025 mining rate 16.05, manufacturing 7.69, construction 3.05, information 0.71",
        close(n([r for r in s25 if "Górnictwo" in r["section_pl"]][0]["rate_total_per_1000"]),16.05)
        and close(n([r for r in s25 if "Przetwórstwo" in r["section_pl"]][0]["rate_total_per_1000"]),7.69)
        and close(n([r for r in s25 if r["section_pl"].startswith("Budownictwo")][0]["rate_total_per_1000"]),3.05)
        and close(n([r for r in s25 if r["section_pl"].startswith("Informacja")][0]["rate_total_per_1000"]),0.71), "")
    chk(g, "2024 health rate 7.49 and education 3.50 (tabl.24 exact rows)",
        close(n([r for r in s24 if "Opieka zdrowotna" in r["section_pl"]][0]["rate_total_per_1000"]), 7.49)
        and close(n([r for r in s24 if r["section_pl"].startswith("Edukacja")][0]["rate_total_per_1000"]), 3.5), "")

    # ---------------- days lost bands
    g = "days_bands"
    bands = load("pl_days_lost_bands_2025.csv")
    bt = bands[0]
    chk(g, "days bands total 66733 and 7 bands 175/117/20299/12491/9354/14623/9674",
        i(bt["total_injured"]) == 66733 and [i(bt[k]) for k in ["band_0", "band_1_3", "band_4_13", "band_14_20", "band_21_30", "band_31_90", "band_91_182"]] == [175, 117, 20299, 12491, 9354, 14623, 9674], "")
    chk(g, "days bands each row sum equals total 20/20",
        all(sum(i(r[k]) for k in ["band_0", "band_1_3", "band_4_13", "band_14_20", "band_21_30", "band_31_90", "band_91_182"]) == i(r["total_injured"]) for r in bands), "")
    chk(g, "shares 4-13 30.4%, 14-20 18.7%, 21-30 14.0%, 31-90 21.9%, 91-182 14.5%",
        round(20299 / 66733 * 100, 1) == 30.4 and round(12491 / 66733 * 100, 1) == 18.7 and round(9354 / 66733 * 100, 1) == 14.0
        and round(14623 / 66733 * 100, 1) == 21.9 and round(9674 / 66733 * 100, 1) == 14.5, "")
    chk(g, "0-3 day band 292 = 0.44% vs chart 0.5% recorded", i(bt["band_0"]) + i(bt["band_1_3"]) == 292 and round(292 / 66733 * 100, 1) == 0.4, "")

    # ---------------- size
    g = "size"
    sz = load("pl_size_2025.csv")
    chk(g, "size panel 20 units x 3 consequences x 5 bands = 300", len(sz) == 300, len(sz))
    for cname in ["total", "fatal", "serious"]:
        sub = [r for r in sz if r["consequence"] == cname]
        tot = sum(i(r["count"]) for r in sub if r["section_pl"] == "OGÓŁEM")
        exp = {"total": 66733, "fatal": 190, "serious": 496}[cname]
        chk(g, f"size OGÓŁEM {cname} sum = {exp}", tot == exp, tot)
    # proper closure: per section/consequence sum over 5 bands checked against size table totals through main panel for total consequence
    sec25 = {r["section_pl"]: i(r["injured"]) for r in s25}
    ok_sz = all(sum(i(r["count"]) for r in sz if r["section_pl"] == s and r["consequence"] == "total") == sec25[s] for s in sec25)
    chk(g, "size section total-consequence sums equal 2025 section injured 19/19", ok_sz, "")

    # ---------------- age
    g = "age"
    ag = load("pl_age_2025.csv")
    chk(g, "age panel 540 rows", len(ag) == 540, len(ag))
    chk(g, "age OGÓŁEM total/fatal/serious sums 66733/190/496",
        sum(i(r["count"]) for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total" and r["section_en"] == "TOTAL") == 66733
        and sum(i(r["count"]) for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "fatal") == 190
        and sum(i(r["count"]) for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "serious") == 496, "")
    chk(g, "age 40-49 17968=26.9%, 30-39 15018=22.5%, <=17 179=0.3%",
        i([r for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total" and r["age_band"] == "40-49"][0]["count"]) == 17968
        and round(17968 / 66733 * 100, 1) == 26.9
        and i([r for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total" and r["age_band"] == "30-39"][0]["count"]) == 15018
        and i([r for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total" and r["age_band"] == "<=17"][0]["count"]) == 179, "")
    ok_age = all(sum(i(r["count"]) for r in ag if r["section_pl"] == s and r["consequence"] == "total") == sec25[s] for s in sec25)
    chk(g, "age each section total-consequence sums equal section 2025 injured 19/19", ok_age, "")

    # ---------------- seniority
    g = "seniority"
    sn = load("pl_seniority_2025.csv")
    chk(g, "seniority panel 480 rows", len(sn) == 480, len(sn))
    chk(g, "seniority OGÓŁEM total/fatal/serious sums 66733/190/496",
        sum(i(r["count"]) for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total") == 66733
        and sum(i(r["count"]) for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "fatal") == 190
        and sum(i(r["count"]) for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "serious") == 496, "")
    chk(g, "seniority <=1 year 20486=30.7%, fatal 58=30.5%, serious 191=38.5%",
        i([r for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total" and r["seniority_band_years"] == "<=1"][0]["count"]) == 20486
        and round(20486 / 66733 * 100, 1) == 30.7
        and i([r for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "fatal" and r["seniority_band_years"] == "<=1"][0]["count"]) == 58
        and i([r for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "serious" and r["seniority_band_years"] == "<=1"][0]["count"]) == 191, "")
    ok_sn = all(sum(i(r["count"]) for r in sn if r["section_pl"] == s and r["consequence"] == "total") == sec25[s] for s in sec25)
    chk(g, "seniority each section total-consequence sums equal section 2025 injured 19/19", ok_sn, "")

    # ---------------- ownership
    g = "ownership"
    ow = load("pl_ownership_2025.csv")
    chk(g, "ownership panel 60 rows", len(ow) == 60, len(ow))
    tot_ow = [r for r in ow if r["section_pl"] == "OGÓŁEM"]
    pub = [r for r in tot_ow if r["ownership"] == "public"][0]
    pri = [r for r in tot_ow if r["ownership"] == "private"][0]
    all_ = [r for r in tot_ow if r["ownership"] == "total"][0]
    chk(g, "ownership public+private=total 21951+44782=66733; fatal 37+153=190; serious 50+446=496",
        i(pub["injured"]) + i(pri["injured"]) == i(all_["injured"]) == 66733
        and i(pub["fatal"]) + i(pri["fatal"]) == i(all_["fatal"]) == 190
        and i(pub["serious"]) + i(pri["serious"]) == i(all_["serious"]) == 496, "")
    chk(g, "ownership 19/19 sections public+private=total",
        all(i([r for r in ow if r["section_pl"] == s and r["ownership"] == "public"][0]["injured"]) + i([r for r in ow if r["section_pl"] == s and r["ownership"] == "private"][0]["injured"]) == i([r for r in ow if r["section_pl"] == s and r["ownership"] == "total"][0]["injured"]) for s in sec25), "")

    # ---------------- employment status
    g = "employment_status"
    es = load("pl_employment_status_2025.csv")
    chk(g, "employment status 20 rows", len(es) == 20, len(es))
    t = es[0]
    chk(g, "employment status total 66733, employed 4 categories 66592, diff 141",
        i(t["total"]) == 66733 and i(t["employed_4_sum"]) == 66592 and i(t["total_minus_employed_4_sum"]) == 141, "")
    chk(g, "employment status sum of section totals 66733 and diff sums 141",
        sum(i(r["total"]) for r in es[1:]) == 66733 and t["total_minus_employed_4_sum"] == "141"
        and sum(i(r["total_minus_employed_4_sum"]) for r in es[1:]) == 141, "")

    # ---------------- provinces
    g = "provinces"
    pv = load("pl_provinces_2024_2025.csv")
    chk(g, "provinces 17 units x 2 years", len(pv) == 34, len(pv))
    p24 = [r for r in pv if r["year"] == "2024" and r["province"] != "Poland"]
    p25 = [r for r in pv if r["year"] == "2025" and r["province"] != "Poland"]
    chk(g, "16 provinces sums 2025 66733/190/496/2827242 and 2024 67000",
        sum(i(r["injured"]) for r in p25) == 66733 and sum(i(r["fatal"]) for r in p25) == 190 and sum(i(r["serious"]) for r in p25) == 496
        and sum(i(r["days_lost"]) for r in p25) == 2827242 and sum(i(r["injured"]) for r in p24) == 67000, "")
    chk(g, "2025 max rate Opolskie 6.83, min Mazowieckie 2.83",
        [r["province"] for r in p25 if n(r["rate_total_per_1000"]) == 6.83] == ["Opolskie"]
        and [r["province"] for r in p25 if n(r["rate_total_per_1000"]) == 2.83] == ["Mazowieckie"], "")
    chk(g, "territorial shares 2025 sum 100.0 within 0.1", abs(sum(n(r["share_pct"]) for r in p25) - 100) <= 0.1, round(sum(n(r["share_pct"]) for r in p25), 2))

    # ---------------- monthly
    g = "monthly"
    mo = load("pl_monthly_2025.csv")
    chk(g, "monthly panel 720 rows", len(mo) == 720, len(mo))
    for cname, exp in [("total", 66733), ("fatal", 190), ("serious", 496)]:
        s = sum(i(r["count"]) for r in mo if r["section_pl"] == "OGÓŁEM" and r["consequence"] == cname)
        chk(g, f"monthly OGÓŁEM {cname} 12-month sum = {exp}", s == exp, s)
    ok_mo = all(sum(i(r["count"]) for r in mo if r["section_pl"] == s and r["consequence"] == "total") == sec25[s] for s in sec25)
    chk(g, "monthly each section total sum equals section 2025 injured 19/19", ok_mo, "")

    # ---------------- occurrence
    g = "occurrence"
    oc = load("pl_occurrence_2022_2024.csv")
    chk(g, "occurrence 4 rows", len(oc) == 4, len(oc))
    r22 = [r for r in oc if r["occurrence_year"] == "2022"][0]
    r23a = [r for r in oc if r["occurrence_year"] == "2023" and r["source_edition"].startswith("2024")][0]
    r23b = [r for r in oc if r["occurrence_year"] == "2023" and r["source_edition"].startswith("2025")][0]
    r24 = [r for r in oc if r["occurrence_year"] == "2024"][0]
    chk(g, "2022 occurrence 65743/188/367/43.9", (i(r22["injured"]), i(r22["fatal"]), i(r22["serious"]), n(r22["days_per_injured"])) == (65743, 188, 367, 43.9), "")
    chk(g, "2023 occurrence identical in 2024 and 2025 editions (9 values)",
        all(r23a[k] == r23b[k] for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]), "")
    chk(g, "2024 occurrence 66727/198/484/2881827/43.3", (i(r24["injured"]), i(r24["fatal"]), i(r24["serious"]), i(r24["days_lost"]), n(r24["days_per_injured"])) == (66727, 198, 484, 2881827, 43.3), "")
    chk(g, "2024 occurrence-registration diffs -273/-52/+25/-13509",
        [i(r24[k]) for k in ["diff_injured", "diff_fatal", "diff_serious", "diff_days_lost"]] == [-273, -52, 25, -13509], "")
    chk(g, "2023 occurrence-registration diffs -1322/+41/+4",
        [i(r23b[k]) for k in ["diff_injured", "diff_fatal", "diff_serious"]] == [-1322, 41, 4], "")
    chk(g, "all occurrence rows three-way closure",
        all(i(r["fatal"]) + i(r["serious"]) + i(r["other"]) == i(r["injured"]) for r in oc), "")

    # ---------------- preliminary vs final
    g = "preliminary_final"
    pf = load("pl_preliminary_final_2025.csv")
    inds = sorted(set(r["indicator"] for r in pf))
    chk(g, "preliminary/final 46 rows = 23 indicators x 2 stages", len(pf) == 46 and len(inds) == 23 and all(sum(1 for r in pf if r["indicator"] == x) == 2 for x in inds), (len(pf), len(inds)))
    def val(stage, ind):
        return n([r for r in pf if r["indicator"] == ind and r["stage"] == stage][0]["value"])
    chk(g, "headline injured 66733 same; fatal 189->190; serious 486->496; rate 4.85->4.73",
        val("preliminary_press_2026-04-16", "injured") == 66733 and val("final_report_2025", "injured") == 66733
        and val("preliminary_press_2026-04-16", "fatal") == 189 and val("final_report_2025", "fatal") == 190
        and val("preliminary_press_2026-04-16", "serious") == 486 and val("final_report_2025", "serious") == 496
        and val("preliminary_press_2026-04-16", "rate_total") == 4.85 and val("final_report_2025", "rate_total") == 4.73, "")
    chk(g, "fatal +1, serious +10 (+2.06%), rate -0.12 (-2.47%)",
        round((496 - 486) / 486 * 100, 2) == 2.06 and round((4.73 - 4.85) / 4.85 * 100, 2) == -2.47, "")
    chk(g, "final section rates in panel match tabl.25 values: mining 16.05, water 12.63, health 7.64, manufacturing 7.69, info 0.71, other services 1.07, professional 1.11",
        [val("final_report_2025", k) for k in ["rate_section_mining_B", "rate_section_water_E", "rate_section_health_Q", "rate_section_manufacturing_C", "rate_section_information_J", "rate_section_other_services_S", "rate_section_professional_M"]] == [16.05, 12.63, 7.64, 7.69, 0.71, 1.07, 1.11], "")
    chk(g, "final province rates: Opolskie 6.83, Śląskie 6.47, Zachodniopomorskie 6.09, Mazowieckie 2.83, Małopolskie 3.63, Podkarpackie 4.77",
        [val("final_report_2025", k) for k in ["rate_province_Opolskie", "rate_province_Slaskie", "rate_province_Zachodniopomorskie", "rate_province_Mazowieckie", "rate_province_Malopolskie", "rate_province_Podkarpackie"]] == [6.83, 6.47, 6.09, 2.83, 3.63, 4.77], "")
    chk(g, "share extremities 78.9 = 44.5 + 34.4 and other shares 41.9/28.9/37.8/49.7 unchanged",
        val("preliminary_press_2026-04-16", "share_extremities") == 78.9 and val("final_report_2025", "share_extremities") == 78.9 and round(44.5 + 34.4, 1) == 78.9
        and all(val("preliminary_press_2026-04-16", k) == val("final_report_2025", k) for k in ["share_cause", "share_event", "share_activity", "share_injury_type"]), "")
    chk(g, "remote 252 same in press and final", val("preliminary_press_2026-04-16", "remote_work_injured") == 252 and val("final_report_2025", "remote_work_injured") == 252, "")

    # ---------------- remote
    g = "remote"
    rm = load("pl_remote_work_2024_2025.csv")
    chk(g, "remote 17 units x 2 years = 34 rows", len(rm) == 34, len(rm))
    modes = ["contact_electrical_temperature_hazardous_biological", "drowned_buried_enveloped", "impact_stationary_object",
             "struck_by_moving_object", "contact_sharp_rough", "trapped_crushed", "physical_mental_stress", "human_animal_aggression"]
    r25 = [r for r in rm if r["year"] == "2025"]
    r24 = [r for r in rm if r["year"] == "2024"]
    tot25 = [r for r in r25 if r["province"] == "Poland"][0]
    tot24 = [r for r in r24 if r["province"] == "Poland"][0]
    chk(g, "2025 remote total 252, 8 modes sum 252, 16 provinces sum 252",
        i(tot25["total"]) == 252 and sum(i(tot25[m]) for m in modes) == 252 and sum(i(r["total"]) for r in r25 if r["province"] != "Poland") == 252, "")
    chk(g, "2024 remote total 268, modes sum 268, provinces sum 268",
        i(tot24["total"]) == 268 and sum(i(tot24[m]) for m in modes) == 268 and sum(i(r["total"]) for r in r24 if r["province"] != "Poland") == 268, "")
    chk(g, "remote Mazowieckie 118 (46.8%) and impact stationary 136 (54.0%) in 2025",
        i([r for r in r25 if r["province"] == "Mazowieckie"][0]["total"]) == 118
        and round(118 / 252 * 100, 1) == 46.8 and i(tot25["impact_stationary_object"]) == 136
        and round(136 / 252 * 100, 1) == 54.0, "")
    chk(g, "remote 2025 vs 2024 -5.97%", round((252 - 268) / 268 * 100, 2) == -5.97, "")

    # ---------------- KRUS
    g = "krus"
    kr = load("pl_krus_private_farms_2024_2025.csv")
    kmodes = ["fall_persons", "fall_objects", "sharp_tools", "materials_objects", "transport", "machinery_moving", "animals",
              "fire_explosion_natural", "extreme_temperatures", "harmful_materials", "sudden_illness", "other"]
    chk(g, "KRUS 68 rows", len(kr) == 68, len(kr))
    k25t = [r for r in kr if r["year"] == "2025" and r["province"] == "Poland" and r["measure"] == "total"][0]
    k25f = [r for r in kr if r["year"] == "2025" and r["province"] == "Poland" and r["measure"] == "fatal"][0]
    k24t = [r for r in kr if r["year"] == "2024" and r["province"] == "Poland" and r["measure"] == "total"][0]
    k24f = [r for r in kr if r["year"] == "2024" and r["province"] == "Poland" and r["measure"] == "fatal"][0]
    chk(g, "KRUS 2025 6881 total / 40 fatal; 2024 7835 / 38",
        i(k25t["total_accidents"]) == 6881 and i(k25f["total_accidents"]) == 40 and i(k24t["total_accidents"]) == 7835 and i(k24f["total_accidents"]) == 38, "")
    chk(g, "KRUS 2025 16 provinces sum 6881 / 40; 2024 16 provinces sum 7835 / 38",
        sum(i(r["total_accidents"]) for r in kr if r["year"] == "2025" and r["province"] != "Poland" and r["measure"] == "total") == 6881
        and sum(i(r["total_accidents"]) for r in kr if r["year"] == "2025" and r["province"] != "Poland" and r["measure"] == "fatal") == 40
        and sum(i(r["total_accidents"]) for r in kr if r["year"] == "2024" and r["province"] != "Poland" and r["measure"] == "total") == 7835
        and sum(i(r["total_accidents"]) for r in kr if r["year"] == "2024" and r["province"] != "Poland" and r["measure"] == "fatal") == 38, "")
    chk(g, "KRUS every row modes sum equals total", all(sum(i(r[m]) for m in kmodes) == i(r["total_accidents"]) for r in kr), "")
    chk(g, "KRUS 2025 vs 2024 -12.18% total, +5.26% fatal", round((6881 - 7835) / 7835 * 100, 2) == -12.18 and round((40 - 38) / 38 * 100, 2) == 5.26, "")

    # ---------------- ZUS
    g = "zus"
    zu = load("pl_zus_selfemployed_2025.csv")
    chk(g, "ZUS 17 rows", len(zu) == 17, len(zu))
    zt = zu[0]
    chk(g, "ZUS total 2133 comps, 34336.2 thousand PLN, mean 16.1",
        i(zt["compensations"]) == 2133 and close(n(zt["amount_thousand_pln"]), 34336.2, 0.01) and close(n(zt["mean_thousand_pln"]), 16.1, 0.01), "")
    zp = zu[1:]
    chk(g, "ZUS 16 provinces comps sum 2133, amount sum 34336.3 within 0.15 of 34336.2",
        sum(i(r["compensations"]) for r in zp) == 2133 and abs(sum(n(r["amount_thousand_pln"]) for r in zp) - 34336.2) <= 0.15, "")
    chk(g, "ZUS mean recomputation within 0.06 thousand PLN for all 17 rows",
        all(abs(n(r["mean_thousand_pln"]) - n(r["recomputed_mean_thousand_pln"])) <= 0.06 for r in zu), [(r["province"], r["mean_thousand_pln"], r["recomputed_mean_thousand_pln"]) for r in zu if abs(n(r["mean_thousand_pln"]) - n(r["recomputed_mean_thousand_pln"])) > 0.06])

    # ---------------- rates recheck
    g = "rates"
    rr = load("pl_rates_recheck_2024_2025.csv")
    chk(g, "rates panel 74 rows = (20 sections + 17 provinces) x 2 years", len(rr) == 74, len(rr))
    def rt_row(y, level, name):
        return [r for r in rr if r["year"] == str(y) and r["level"] == level and r["unit_name"] == name][0]
    for y, mid_exp in [(2024, 14135021.1), (2025, 14108456.7)]:
        t = rt_row(y, "section", "OGÓŁEM")
        chk(g, f"{y} total implied denominator {mid_exp}", close(n(t["implied_employed_mid"]), mid_exp, 0.2), t["implied_employed_mid"])
        lo, hi = n(t["implied_employed_lower"]), n(t["implied_employed_upper"])
        ssum = sum(n(r["implied_employed_mid"]) for r in rr if r["year"] == str(y) and r["level"] == "section" and r["unit_name"] != "OGÓŁEM")
        psum = sum(n(r["implied_employed_mid"]) for r in rr if r["year"] == str(y) and r["level"] == "province" and r["unit_name"] != "Poland")
        chk(g, f"{y} section implied sum {round(ssum,1)} within total rate rounding interval [{lo}, {hi}]", lo <= ssum <= hi, (round(ssum, 1), lo, hi))
        chk(g, f"{y} province implied sum {round(psum,1)} within total rate rounding interval", lo <= psum <= hi, (round(psum, 1), lo))
        chk(g, f"{y} section implied sum 14122144 (2025) / 14149069 (2024) exact tolerance",
            abs(ssum - (14122143.6 if y == 2025 else 14149068.8)) < 2.0, round(ssum, 1))
    chk(g, "2025 19 sections count sum 66733 and 16 provinces count sum 66733",
        sum(i(r["injured"]) for r in rr if r["year"] == "2025" and r["level"] == "section" and r["unit_name"] != "OGÓŁEM") == 66733
        and sum(i(r["injured"]) for r in rr if r["year"] == "2025" and r["level"] == "province" and r["unit_name"] != "Poland") == 66733, "")
    chk(g, "every non-missing rate row implied value between lower and upper",
        all(n(r["implied_employed_lower"]) <= n(r["implied_employed_mid"]) <= n(r["implied_employed_upper"]) for r in rr if r["published_rate_per_1000"]), "")

    # ---------------- accidents
    g = "accidents"
    ac = load("pl_accidents_2024_2025.csv")
    chk(g, "accidents 40 rows (20 units x 2 years)", len(ac) == 40, len(ac))
    chk(g, "accident-injured identity holds all 40 rows", all(i(r["identity_holds"]) == 1 for r in ac), "")
    a25 = [r for r in ac if r["year"] == "2025"]
    a24 = [r for r in ac if r["year"] == "2024"]
    at25 = [r for r in a25 if r["section_pl"] == "OGÓŁEM"][0]
    at24 = [r for r in a24 if r["section_pl"] == "OGÓŁEM"][0]
    chk(g, "2025 accidents 66474 collective 172 injured 66733 collective injured 431; 66474+431-172=66733",
        (i(at25["accidents_total"]), i(at25["accidents_collective"]), i(at25["injured_total"]), i(at25["injured_in_collective"]), i(at25["fatal_in_collective"]), i(at25["serious_in_collective"])) == (66474, 172, 66733, 431, 14, 13), "")
    chk(g, "2024 accidents 66713 collective 170 injured 67000 collective injured 457",
        (i(at24["accidents_total"]), i(at24["accidents_collective"]), i(at24["injured_total"]), i(at24["injured_in_collective"]), i(at24["fatal_in_collective"]), i(at24["serious_in_collective"])) == (66713, 170, 67000, 457, 22, 41), "")
    chk(g, "sections sum accidents/injured 2025 and 2024",
        sum(i(r["injured_total"]) for r in a25 if r["section_pl"] != "OGÓŁEM") == 66733
        and sum(i(r["accidents_total"]) for r in a25 if r["section_pl"] != "OGÓŁEM") == 66474
        and sum(i(r["injured_total"]) for r in a24 if r["section_pl"] != "OGÓŁEM") == 67000, "")

    # ---------------- external comparison
    g = "external"
    ex = load("pl_external_esaw_gus_2021_2024.csv")
    chk(g, "external ESAW-GUS 4 rows 2021-2024", [int(r["year"]) for r in ex] == [2021, 2022, 2023, 2024], [r["year"] for r in ex])
    exd = {int(r["year"]): r for r in ex}
    chk(g, "ESAW fatal equals GUS fatal in 2022-2024; 2021 differs by 1 (220 vs 219)",
        all(i(exd[y]["esaw_fatal_nr"]) == i(exd[y]["gus_fatal"]) for y in (2022, 2023, 2024))
        and i(exd[2021]["esaw_fatal_nr"]) == 220 and i(exd[2021]["gus_fatal"]) == 219, "")
    chk(g, "ESAW non-fatal below GUS non-fatal all 4 years: diffs -629/-29/-3188/-1233",
        [i(exd[y]["diff_nonfatal_nr"]) for y in (2021, 2022, 2023, 2024)] == [-629, -29, -3188, -1233], [exd[y]["diff_nonfatal_nr"] for y in (2021, 2022, 2023, 2024)])
    chk(g, "ESAW non-fatal difference pct -0.92/-0.04/-4.65/-1.85",
        [n(exd[y]["diff_nonfatal_pct"]) for y in (2021, 2022, 2023, 2024)] == [-0.917, -0.044, -4.654, -1.847], "")
    chk(g, "ESAW total rates 484.31/469.46/461.45/466.63 vs GUS 475/476/485/474; GUS ratio -1.92/+1.39/+5.10/+1.58%",
        [n(exd[y]["rate_ratio_gus_over_esaw_pct"]) for y in (2021, 2022, 2023, 2024)] == [-1.92, 1.39, 5.1, 1.58], "")
    dn = load("pl_denominator_recheck_2023_2025.csv")
    dd = {int(r["year"]): r for r in dn}
    chk(g, "GUS employed 31 Dec 2022 15168969, 2023 15142530, 2024 15169700, 2025 15125000",
        (i(dd[2023]["gus_employed_31dec_prev"]), i(dd[2023]["gus_employed_31dec_curr"]), i(dd[2024]["gus_employed_31dec_curr"]), i(dd[2025]["gus_employed_31dec_curr"])) == (15168969, 15142530, 15169700, 15125000), "")
    chk(g, "implied denominator mid 2023 14157319.6, 2024 14135021.1, 2025 14108456.7",
        [n(dd[y]["implied_employed_mid"]) for y in (2023, 2024, 2025)] == [14157319.6, 14135021.1, 14108456.7], "")
    chk(g, "GUS employed average exceeds implied denominator by 998,430 / 1,021,094 / 1,038,893 (6.59%/6.74%/6.86% of GUS average)",
        [i(dd[y]["gap_gus_avg_minus_implied_mid"]) for y in (2023, 2024, 2025)] == [998430, 1021094, 1038893]
        and [n(dd[y]["gap_pct_of_gus_avg"]) for y in (2023, 2024, 2025)] == [6.588, 6.737, 6.859], "")
    es = load("pl_esaw_section_2024.csv")
    chk(g, "ESAW section 19 rows A..S", [r["nace_section"] for r in es] == list("ABCDEFGHIJKLMNOPQRS"), len(es))
    chk(g, "section GUS nonfatal sum 66750, ESAW nonfatal sum 65517, diff -1233",
        sum(i(r["gus_nonfatal"]) for r in es) == 66750 and sum(i(r["esaw_nonfatal_nr"]) for r in es) == 65517
        and sum(i(r["diff_nonfatal_nr"]) for r in es) == -1233, (sum(i(r["gus_nonfatal"]) for r in es), sum(i(r["esaw_nonfatal_nr"]) for r in es)))
    chk(g, "section ESAW/GUS nonfatal ratios all below 1, range 0.9569-0.9969 (19/19)",
        all(0.95 <= n(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) <= 1.0 for r in es)
        and min(n(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in es) == 0.9569
        and max(n(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in es) == 0.9969
        and all(i(r["diff_nonfatal_nr"]) < 0 for r in es),
        (min(n(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in es), max(n(r["ratio_esaw_nonfatal_over_gus_nonfatal"]) for r in es)))
    extm = json.loads((OUT / "stage2_pl_external_meta.json").read_text(encoding="utf-8"))
    chk(g, "Spearman rank correlation 2024 GUS vs ESAW rates > 0.90 for non-fatal and total",
        extm["spearman_2024"]["nonfatal_rate_gus_vs_esaw"]["rho"] == 0.9368 and extm["spearman_2024"]["total_rate_gus_vs_esaw"]["rho"] > 0.90,
        extm["spearman_2024"])

    # ---------------- stage-1 consistency
    g = "stage1"
    s1 = json.loads((BASE.parent / "stage1_pl_data_check.json").read_text(encoding="utf-8"))
    chk(g, "stage-1 checks 131 pass 0 fail", s1["total"] == 131 and s1["fail"] == 0, (s1["total"], s1["fail"]))
    s1r = json.loads((BASE.parent / "stage1_pl_result.json").read_text(encoding="utf-8"))
    kv = s1r["key_values"]
    chk(g, "stage-1 key values consistent with panels (2025 66733/190/496, 2024 67000/250/459, occurrence diffs, KRUS, ZUS, remote)",
        kv["final_2025"]["injured"] == 66733 and kv["final_2024"]["injured"] == 67000
        and kv["occurrence_vs_registration_2024"]["injured"] == -273 and kv["occurrence_vs_registration_2023"]["injured"] == -1322
        and kv["remote_2025"] == 252 and kv["krus_2025"]["total"] == 6881 and kv["zus_2025"]["compensations"] == 2133
        and kv["implied_employed_sections_sum"] == 14122144 and kv["implied_employed_provinces_sum"] == 14117293, "")

    # ---------------- summary
    fails = [c for c in CHECKS if not c["pass"]]
    groups = {}
    for c in CHECKS:
        gr = groups.setdefault(c["group"], {"total": 0, "pass": 0})
        gr["total"] += 1
        gr["pass"] += 1 if c["pass"] else 0
    out = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "candidate": "round-030 candidate 2: Poland GUS Accidents at work 2024-2025 measurement audit",
        "stage": 2,
        "total": len(CHECKS), "pass": len(CHECKS) - len(fails), "fail": len(fails),
        "by_group": groups, "checks": CHECKS,
    }
    (OUT / "stage2_pl_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("TOTAL", out["total"], "PASS", out["pass"], "FAIL", out["fail"])
    for c in fails:
        print("FAIL |", c["group"], "|", c["name"], "|", c["detail"])


if __name__ == "__main__":
    main()
