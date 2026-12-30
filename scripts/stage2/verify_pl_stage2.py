# -*- coding: utf-8 -*-
"""Independent verification of the Poland stage-2 panels by direct cell reads, Decimal recomputation and raw-source re-extraction."""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from pathlib import Path

import openpyxl
import pymupdf
import xlrd

BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "sources"
HIST = BASE / "historical"
OUT = BASE.parents[2] / "阶段2-B-波兰GUS工作事故统计测量审计"
CHECKS = []


def chk(name, ok, detail=""):
    CHECKS.append({"name": name, "pass": bool(ok), "detail": str(detail)[:350]})


def load(name):
    with (OUT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("\u00a0", "").replace(" ", "").strip()
    if s in ("", "-", "•", "●", ".", "x", "X"):
        return None
    try:
        return float(s.replace(",", "."))
    except Exception:
        return None


def fn(x):
    v = num(x)
    return 0.0 if v is None else v


def r2h(x):
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def main():
    wb25 = openpyxl.load_workbook(SRC / "PL_GUS_2025_tablice.xlsx", data_only=True)
    wb24 = openpyxl.load_workbook(SRC / "PL_GUS_2024_tablice.xlsx", data_only=True)

    main2 = load("pl_main_2024_2025.csv")
    m2 = {int(r["year"]): r for r in main2}
    # ---- direct cell reads tabl.1 rows 6-7
    ws = wb25["tabl.1"]
    vals24 = [num(ws.cell(r, c).value) for r in (6,) for c in range(3, 12)]
    vals25 = [num(ws.cell(r, c).value) for r in (7,) for c in range(3, 12)]
    exp24 = [num(m2[2024][k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]]
    exp25 = [num(m2[2025][k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]]
    chk("direct tabl.1 row6 2024 nine values match panel", vals24 == exp24, (vals24, exp24))
    chk("direct tabl.1 row7 2025 nine values match panel", vals25 == exp25, (vals25, exp25))

    # ---- direct cell reads for 19 section rows in tabl.1
    sec = load("pl_sections_2024_2025.csv")
    s24 = {r["section_pl"]: r for r in sec if r["year"] == "2024"}
    s25 = {r["section_pl"]: r for r in sec if r["year"] == "2025"}
    top_rows = [9, 12, 15, 90, 93, 96, 99, 102, 105, 108, 111, 114, 117, 120, 123, 126, 129, 132, 135]
    ok_sec = True
    for r in top_rows:
        name = str(ws.cell(r, 1).value).strip()
        for idx, yr in enumerate((2024, 2025)):
            rr = r + idx
            raw = [num(ws.cell(rr, c).value) for c in range(3, 12)]
            p = (s24 if yr == 2024 else s25)[name]
            pv = [num(p[k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]]
            norm_raw = [0.0 if x is None else x for x in raw]
            norm_pv = [0.0 if x is None else x for x in pv]
            if norm_raw != norm_pv:
                ok_sec = False
                chk(f"section direct mismatch {name} {yr}", False, (raw, pv))
    chk("direct tabl.1 19 section rows 2024 & 2025 match sections panel (38 blocks)", ok_sec, "")

    # ---- rates direct & Decimal
    rr = load("pl_rates_recheck_2024_2025.csv")
    t25 = [r for r in rr if r["year"] == "2025" and r["level"] == "section" and r["unit_name"] == "OGÓŁEM"][0]
    ws25 = wb25["tabl.25"]
    raw_rates = [num(ws25.cell(5, c).value) for c in range(2, 9)]
    chk("direct tabl.25 row5 rates 4.73/4.20/5.21/0.01/0.04/4.68/200.18",
        raw_rates[:6] == [4.73, 4.2, 5.21, 0.01, 0.04, 4.68] and abs(raw_rates[6] - 200.17546065505547) < 1e-6, raw_rates)
    mid = Decimal(66733) / Decimal("4.73") * Decimal(1000)
    lo = Decimal(66733) / Decimal("4.735") * Decimal(1000)
    hi = Decimal(66733) / Decimal("4.725") * Decimal(1000)
    chk("Decimal implied denominator 2025 14108456.66 within 14109358.6-14123386.2 check",
        abs(mid - Decimal("14108456.66")) < Decimal("0.01") and abs(lo - Decimal("14093558.60")) < Decimal("0.01")
        and abs(hi - Decimal("14123386.24")) < Decimal("0.01"), (str(mid), str(lo), str(hi)))
    chk("panel 2025 implied mid/lower/upper match Decimal recomputation",
        abs(Decimal(t25["implied_employed_mid"]) - mid) < Decimal("0.11")
        and abs(Decimal(t25["implied_employed_lower"]) - lo) < Decimal("0.11")
        and abs(Decimal(t25["implied_employed_upper"]) - hi) < Decimal("0.11"), t25)
    # published 2-dp rate rounding of exact ratio using implied mid
    exact_rate = Decimal(66733) / mid * Decimal(1000)
    chk("2-dp ROUND_HALF_UP of count/implied_mid*1000 equals 4.73", r2h(exact_rate) == Decimal("4.73"), str(exact_rate))
    # section/province sums within total interval for both years
    ok_interval = True
    for y in ("2024", "2025"):
        tr = [r for r in rr if r["year"] == y and r["level"] == "section" and r["unit_name"] == "OGÓŁEM"][0]
        lo_, hi_ = Decimal(tr["implied_employed_lower"]), Decimal(tr["implied_employed_upper"])
        ss = sum(Decimal(r["implied_employed_mid"]) for r in rr if r["year"] == y and r["level"] == "section" and r["unit_name"] != "OGÓŁEM")
        ps = sum(Decimal(r["implied_employed_mid"]) for r in rr if r["year"] == y and r["level"] == "province" and r["unit_name"] != "Poland")
        if not (lo_ <= ss <= hi_ and lo_ <= ps <= hi_):
            ok_interval = False
            chk(f"{y} sums outside interval", False, (str(ss), str(ps), str(lo_), str(hi_)))
    chk("2024 & 2025 section and province implied sums both inside total-rate rounding interval", ok_interval, "")
    # direct 2024 rates row 5
    ws24r = wb24["tabl.24"]
    raw24 = [num(ws24r.cell(5, c).value) for c in range(2, 8)]
    chk("direct 2024 tabl.24 row5 4.74/4.06/5.35/0.02/0.03/4.69", raw24 == [4.74, 4.06, 5.35, 0.02, 0.03, 4.69], raw24)

    # ---- direct tabl.2/4/7/8/9/6 checks against panels
    ws = wb25["tabl.2"]
    ow = load("pl_ownership_2025.csv")
    chk("direct tabl.2 OGÓŁEM rows 5-7 a/b/c = 66733/21951/44782",
        [num(ws.cell(5, 3).value), num(ws.cell(6, 3).value), num(ws.cell(7, 3).value)] == [66733, 21951, 44782]
        and [num(ws.cell(5 + k, 4).value) for k in range(3)] == [190, 37, 153], "")
    chk("panel ownership OGÓŁEM values match direct", [num(r["injured"]) for r in ow if r["section_pl"] == "OGÓŁEM"] == [66733, 21951, 44782], "")

    ws = wb25["tabl.4"]
    sz = load("pl_size_2025.csv")
    d4 = [num(ws.cell(r, c).value) for r in (5, 6, 7) for c in range(3, 9)]
    chk("direct tabl.4 OGÓŁEM 3 consequences x 6 values",
        d4[0:6] == [66733, 3902, 13693, 21573, 9043, 18522] and d4[6:12] == [190, 44, 56, 49, 10, 31]
        and d4[12:18] == [496, 107, 130, 150, 45, 64], "")
    chk("panel size OGÓŁEM consequence band values match direct",
        [int(r["count"]) for r in sz if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total"] == [3902, 13693, 21573, 9043, 18522]
        and [int(r["count"]) for r in sz if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "fatal"] == [44, 56, 49, 10, 31]
        and [int(r["count"]) for r in sz if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "serious"] == [107, 130, 150, 45, 64], "")

    ws = wb25["tabl.7"]
    ag = load("pl_age_2025.csv")
    chk("direct tabl.7 OGÓŁEM total age row 66733/179/620/11460/15018/17968/8428/7290/4355/1415",
        [num(ws.cell(5, c).value) for c in range(3, 13)] == [66733, 179, 620, 11460, 15018, 17968, 8428, 7290, 4355, 1415], "")
    chk("panel age OGÓŁEM total rows match direct",
        [int(r["count"]) for r in ag if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total"] == [179, 620, 11460, 15018, 17968, 8428, 7290, 4355, 1415], "")

    ws = wb25["tabl.8"]
    sn = load("pl_seniority_2025.csv")
    chk("direct tabl.8 OGÓŁEM total row 66733/20486/11676/7154/11749/5229/4352/3748/2339",
        [num(ws.cell(5, c).value) for c in range(3, 12)] == [66733, 20486, 11676, 7154, 11749, 5229, 4352, 3748, 2339], "")
    chk("panel seniority OGÓŁEM total rows match direct",
        [int(r["count"]) for r in sn if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total"] == [20486, 11676, 7154, 11749, 5229, 4352, 3748, 2339], "")

    ws = wb25["tabl.9"]
    es = load("pl_employment_status_2025.csv")
    chk("direct tabl.9 OGÓŁEM row6 66733/47308/17002/2031/251 and panel total row",
        [num(ws.cell(6, c).value) for c in range(2, 7)] == [66733, 47308, 17002, 2031, 251]
        and [num(es[0][k]) for k in ["total", "indefinite_contract", "definite_contract", "other_contract", "vocational_training"]] == [66733, 47308, 17002, 2031, 251], "")

    ws = wb25["tabl.6"]
    mo = load("pl_monthly_2025.csv")
    chk("direct tabl.6 OGÓŁEM a row months sum 66733 and panel matches",
        sum(num(ws.cell(5, c).value) for c in range(4, 16)) == 66733
        and sum(int(r["count"]) for r in mo if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total") == 66733, "")
    chk("tabl.6 Jan 2025 total 5658 and Dec 4577 panel matches",
        [int(r["count"]) for r in mo if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total"][0] == 5658
        and [int(r["count"]) for r in mo if r["section_pl"] == "OGÓŁEM" and r["consequence"] == "total"][-1] == 4577, "")

    ws = wb25["tabl.5"]
    ac = load("pl_accidents_2024_2025.csv")
    chk("direct tabl.5 OGÓŁEM 2024/2025 rows match panel",
        [num(ws.cell(7, c).value) for c in range(3, 9)] == [66713, 170, 67000, 457, 22, 41]
        and [num(ws.cell(8, c).value) for c in range(3, 9)] == [66474, 172, 66733, 431, 14, 13]
        and [int(ac[0][k]) for k in ["accidents_total", "accidents_collective", "injured_total", "injured_in_collective", "fatal_in_collective", "serious_in_collective"]] == [66713, 170, 67000, 457, 22, 41], "")

    ws = wb25["tabl.38"]
    oc = load("pl_occurrence_2022_2024.csv")
    chk("direct tabl.38 rows 6-7 occurrence 2023/2024 match panel",
        [num(ws.cell(6, c).value) for c in range(3, 12)] == [67341, 100, 209, 335, 66797, 27287, 142, 2858923, 42.6]
        and [num(ws.cell(7, c).value) for c in range(3, 12)] == [66727, 100, 198, 484, 66045, 27111, 164, 2881827, 43.3], "")
    ws24o = wb24["tabl.37"]
    chk("direct 2024 tabl.37 row6 occurrence 2022 65743/188/367/43.9",
        [num(ws24o.cell(6, c).value) for c in range(3, 12)] == [65743, 100, 188, 367, 65188, 25542, 111, 2875601, 43.9], "")
    chk("panel occurrence 2022/2024 match direct",
        [int(r["injured"]) for r in oc if r["occurrence_year"] == "2022"] == [65743]
        and [int(r["injured"]) for r in oc if r["occurrence_year"] == "2024"] == [66727], "")

    ws = wb25["tabl.39"]
    rm = load("pl_remote_work_2024_2025.csv")
    chk("direct tabl.39 row5 remote 2025 252 + 8 modes",
        [num(ws.cell(5, c).value) for c in range(2, 11)] == [252, 11, None, 136, 9, 29, 2, 63, 2], [num(ws.cell(5, c).value) for c in range(2, 11)])
    chk("panel remote Poland 2025 values match direct",
        [int(rm[1][k]) for k in ["total", "contact_electrical_temperature_hazardous_biological", "drowned_buried_enveloped", "impact_stationary_object", "struck_by_moving_object", "contact_sharp_rough", "trapped_crushed", "physical_mental_stress", "human_animal_aggression"]] == [252, 11, 0, 136, 9, 29, 2, 63, 2], "")
    ws24rm = wb24["tabl.38 "]
    chk("direct 2024 tabl.38 ' row5 remote 2024 268 matches panel", num(ws24rm.cell(5, 2).value) == 268 and int(rm[0]["total"]) == 268, "")

    ws = wb25["tabl.37"]
    kr = load("pl_krus_private_farms_2024_2025.csv")
    chk("direct tabl.37 OGÓŁEM a/b row6/7 6881/40 and modes match panel",
        num(ws.cell(6, 3).value) == 6881 and num(ws.cell(7, 3).value) == 40
        and num(ws.cell(6, 15).value) == 639 and num(ws.cell(7, 15).value) == 2
        and int([r for r in kr if r["year"] == "2025" and r["province"] == "Poland" and r["measure"] == "total"][0]["other"]) == 639, "")
    ws24kr = wb24["tabl.36"]
    chk("direct 2024 tabl.36 row6/7 KRUS 7835/38", num(ws24kr.cell(6, 3).value) == 7835 and num(ws24kr.cell(7, 3).value) == 38, "")

    ws = wb25["tabl.36"]
    zu = load("pl_zus_selfemployed_2025.csv")
    chk("direct tabl.36 row5 ZUS 2133/34336.2/16.1", [num(ws.cell(5, c).value) for c in range(2, 5)] == [2133, 34336.2, 16.1], "")
    chk("panel ZUS total matches direct", [num(zu[0][k]) for k in ["compensations", "amount_thousand_pln", "mean_thousand_pln"]] == [2133, 34336.2, 16.1], "")

    # provinces direct total row and Mazowieckie/Opolskie
    ws = wb25["tabl.26"]
    pv = load("pl_provinces_2024_2025.csv")
    chk("direct tabl.26 OGÓŁEM 2024/2025 rows",
        [num(ws.cell(6, c).value) for c in range(3, 10)] == [67000, 100, 250, 459, 66291, 27310, 2895336]
        and [num(ws.cell(7, c).value) for c in range(3, 10)] == [66733, 100, 190, 496, 66047, 28309, 2827242]
        and num(ws.cell(9, 3).value) == 4.73, "")
    chk("panel provinces Poland rows 2024/2025 match direct",
        [int(r["injured"]) for r in pv if r["province"] == "Poland"] == [67000, 66733]
        and [num(r["rate_total_per_1000"]) for r in pv if r["province"] == "Poland"] == [4.74, 4.73], "")

    # ---- historical main series via explicit coordinates (independent of scanning parser)
    def xlsx_pair(path, rows, year_col, val_start):
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        cand = [n for n in wb.sheetnames if n.strip().lower() == "tabl.1"][0]
        ws = wb[cand]
        out = {}
        for r in rows:
            yr = int(num(ws.cell(r, year_col).value))
            vals = [num(ws.cell(r, c).value) for c in range(val_start, val_start + 9)]
            out[yr] = vals
        return out

    # read_only worksheets only support cell()? use iter approach avoided; read_only cell not supported -> use normal workbook
    def xlsx_pair2(path, rows, year_col, val_start):
        wb = openpyxl.load_workbook(path, data_only=True)
        cand = [n for n in wb.sheetnames if n.strip().lower() == "tabl.1"][0]
        ws = wb[cand]
        out = {}
        for r in rows:
            yr = int(num(ws.cell(r, year_col).value))
            vals = [num(ws.cell(r, c).value) for c in range(val_start, val_start + 9)]
            out[yr] = vals
        wb.close()
        return out

    main_ms = load("pl_main_series_2010_2025.csv")
    msd = {int(r["year"]): r for r in main_ms}
    specs = [
        ("PL_GUS_2014_wypadki_przy_pracy_w_2014_tabele.xlsx", (15, 16), 4, 5),
        ("PL_GUS_2015_wypadki_przy_pracy_w_2015_r__-_tablice_do_internetu.xlsx", (13, 14), 4, 5),
        ("PL_GUS_2016_tablice_wypadki_przy_pracy_w_2016.xlsx", (13, 14), 3, 4),
        ("PL_GUS_2017_tablice_wypadki_przy_pracy_w_2017.xlsx", (6, 7), 2, 4),
        ("PL_GUS_2018_wypadki_przy_pracy_w_2018_tablice.xlsx", (7, 8), 2, 4),
        ("PL_GUS_2019_tablice_-_wypadki_przy_pracy_w_2019.xlsx", (6, 7), 2, 3),
        ("PL_GUS_2020_tablice_wypadki_przy_pracy_w_2020.xlsx", (6, 7), 2, 3),
        ("PL_GUS_2021_tablice_wypadki_przy_pracy_2021.xlsx", (6, 7), 2, 3),
        ("PL_GUS_2022_tablice_wypadki_przy_pracy_2022.xlsx", (6, 7), 2, 3),
        ("PL_GUS_2023_wypadki_przy_pracy_w_2023_r._tablice.xlsx", (6, 7), 2, 3),
        ("PL_GUS_2024_wypadki_przy_pracy_2024_tablice.xlsx", (6, 7), 2, 3),
    ]
    ok_hist = True
    def row_match(v, pv):
        return v[:8] == pv[:8] and abs((v[8] or 0) - (pv[8] or 0)) <= 0.05
    for fname, rows, yc, vs in specs:
        d = xlsx_pair2(HIST / fname, rows, yc, vs)
        for yr, v in d.items():
            pv = [num(msd[yr][k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]]
            if not row_match(v, pv):
                ok_hist = False
                chk(f"hist direct mismatch {fname[:18]} {yr}", False, (v, pv))
    chk("direct coordinate re-read of 11 historical xlsx editions matches main series panel", ok_hist, "")
    # 2025 edition direct
    d25 = xlsx_pair2(SRC / "PL_GUS_2025_tablice.xlsx", (6, 7), 2, 3)
    ok25 = all([num(msd[y][k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]] == v for y, v in d25.items())
    chk("direct coordinate re-read 2025 edition rows 6-7 matches main series panel", ok25, "")
    # 2013 xls direct
    bk = xlrd.open_workbook(HIST / "PL_GUS_2013_wypadki_przy_pracy_w_2013_r.__excel__internet.xls")
    sh = bk.sheet_by_name("tabl.1 ")
    okx = True
    for r in (14, 15):
        yr = int(sh.cell_value(r, 3))
        v = [num(sh.cell_value(r, c)) for c in range(4, 13)]
        pv = [num(msd[yr][k]) for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]]
        okx &= (v[:8] == pv[:8] and abs(v[8] - pv[8]) <= 0.05)
    chk("direct xls 2013 rows 15-16 match 2012/2013 main series panel", okx, "")
    # PDF 2011/2012 token presence for 2010-2012
    t11 = " ".join(pg.get_text() for pg in pymupdf.open(HIST / "PL_GUS_2011_pw_wypadki_przy_pracy_2011.pdf"))
    t12 = " ".join(pg.get_text() for pg in pymupdf.open(HIST / "PL_GUS_2012_pw_wypadki_przy_pracy_w_2012.pdf"))
    tok_ok = all(x in t11 for x in ["94207", "97222", "3908268", "3996121"]) and all(x in t12 for x in ["97222", "91000", "3820973", "30386"])
    chk("PDF 2011/2012 raw token verification for 2010-2012 main counts", tok_ok, "")

    # ---- external direct re-extraction
    def decode(j):
        dims = j["id"]; sizes = j["size"]
        im = {d: {int(v): k for k, v in j["dimension"][d]["category"]["index"].items()} for d in dims}
        out = {}
        for flat, val in j["value"].items():
            nn = int(flat); co = {}
            for d, sz in reversed(list(zip(dims, sizes))):
                co[d] = im[d][nn % sz]; nn //= sz
            out[tuple(co[d] for d in dims)] = val
        return out
    nf = decode(json.loads((BASE / "external" / "PL_eurostat_hsw_n2_01.json").read_text(encoding="utf-8")))
    ft = decode(json.loads((BASE / "external" / "PL_eurostat_hsw_n2_02.json").read_text(encoding="utf-8")))
    ex = {int(r["year"]): r for r in load("pl_external_esaw_gus_2021_2024.csv")}
    chk("direct ESAW 2024 totals 65517/464.86 and fatal 250/1.77 match panel",
        nf[("A", "NR", "TOTAL", "T", "PL", "2024")] == 65517 and nf[("A", "RT_INC", "TOTAL", "T", "PL", "2024")] == 464.86
        and ft[("A", "NR", "TOTAL", "PL", "2024")] == 250 and ft[("A", "RT_INC", "TOTAL", "PL", "2024")] == 1.77
        and int(ex[2024]["esaw_nonfatal_nr"]) == 65517 and num(ex[2024]["esaw_nonfatal_rate_per_100k"]) == 464.86, "")
    chk("direct ESAW section J 2024 nonfatal 355 / 66.17 matches section panel",
        nf[("A", "NR", "J", "T", "PL", "2024")] == 355 and nf[("A", "RT_INC", "J", "T", "PL", "2024")] == 66.17, "")
    esm = load("pl_esaw_section_2024.csv")
    chk("panel ESAW section 2024 J/B values match direct",
        [int(r["esaw_nonfatal_nr"]) for r in esm if r["nace_section"] == "J"] == [355]
        and [int(r["esaw_nonfatal_nr"]) for r in esm if r["nace_section"] == "B"] == [2285], "")
    # external meta spearman recompute
    from scipy.stats import spearmanr
    rho1 = spearmanr([float(r["gus_rate_total_per_1000"]) for r in esm], [float(r["esaw_nonfatal_rate_per_100k"]) for r in esm]).statistic
    chk("independent Spearman recompute non-fatal = 0.9368", abs(rho1 - 0.9368) < 1e-4, rho1)

    # denominator recompute using direct GUS bytes & signal tokens
    dn = {int(r["year"]): r for r in load("pl_denominator_recheck_2023_2025.csv")}
    tok24 = "15169,7 tys" in " ".join(pg.get_text() for pg in pymupdf.open(BASE / "employment" / "PL_GUS_pracujacy_dec2024.pdf"))
    tok25 = "15125,0 tys" in " ".join(pg.get_text() for pg in pymupdf.open(BASE / "employment" / "PL_GUS_pracujacy_dec2025.pdf"))
    chk("GUS employment signal PDF tokens 15169,7 tys and 15125,0 tys present", tok24 and tok25, (tok24, tok25))
    gap25 = (Decimal("15169700") + Decimal("15125000")) / Decimal(2) - Decimal(66733) / Decimal("4.73") * Decimal(1000)
    chk("Decimal denominator gap 2025 = 1038893.3", abs(gap25 - Decimal("1038893.3")) < Decimal("0.1")
        and abs(Decimal(dn[2025]["gap_gus_avg_minus_implied_mid"]) - gap25) < Decimal("0.2"), str(gap25))
    chk("GUS employed average 2025 15,147,350 from signals 15,169,700 and 15,125,000", Decimal(dn[2025]["gus_employed_average"]) == Decimal("15147350"), dn[2025]["gus_employed_average"])

    # ---- cross panel closure checks
    sec25 = {r["section_pl"]: int(r["injured"]) for r in sec if r["year"] == "2025"}
    chk("cross-panel: accidents injured_total by section matches sections panel 19/19",
        all(int(r["injured_total"]) == sec25[r["section_pl"]] for r in load("pl_accidents_2024_2025.csv") if r["year"] == "2025" and r["section_pl"] != "OGÓŁEM"), "")
    pv25 = [r for r in load("pl_provinces_2024_2025.csv") if r["year"] == "2025" and r["province"] != "Poland"]
    chk("cross-panel: provinces 2025 sum equals main 66733", sum(int(r["injured"]) for r in pv25) == 66733, "")
    chk("cross-panel: main 2024 67000 equals 2023+2024 registration? no, consistent with sections/provinces",
        sum(int(r["injured"]) for r in sec if r["year"] == "2024") == 67000, "")

    fails = [c for c in CHECKS if not c["pass"]]
    out = {"generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "total": len(CHECKS), "pass": len(CHECKS) - len(fails), "fail": len(fails), "checks": CHECKS}
    (OUT / "stage2_pl_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("VERIFY TOTAL", out["total"], "PASS", out["pass"], "FAIL", out["fail"])
    for c in fails:
        print("FAIL |", c["name"], "|", c["detail"])


if __name__ == "__main__":
    main()
