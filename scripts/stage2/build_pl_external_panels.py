# -*- coding: utf-8 -*-
"""Build Poland stage-2 external comparison panels: Eurostat ESAW vs GUS, and GUS employment denominator recheck."""
import csv
import json
import re
from pathlib import Path

import openpyxl
import pymupdf
from scipy.stats import spearmanr

BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "sources"
HIST = BASE / "historical"
EMP = BASE / "employment"
EXT = BASE / "external"
OUT = BASE.parents[2] / "阶段2-B-波兰GUS工作事故统计测量审计"
PANELS = OUT


def num(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("\u00a0", " ").strip().replace(" ", "")
    if s in ("", "-", "•", "●", "x", "X", "…", ".", "–", "—"):
        return None
    try:
        return float(s.replace(",", "."))
    except Exception:
        return None


def norm(s):
    s = str(s or "").lower()
    s = s.translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))
    return re.sub(r"[^a-ząćęłńóśźż]", "", s)


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return ("%.10g" % v)
    return str(v)


def write_csv(name, header, rows, folder=OUT):
    p = folder / name
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(v) for v in r])
    return {"rows": len(rows), "cols": len(header), "bytes": p.stat().st_size}


def decode_eurostat(j):
    dims = j["id"]
    sizes = j["size"]
    cats = {d: j["dimension"][d]["category"] for d in dims}
    idx_maps = {d: {int(v): k for k, v in cats[d]["index"].items()} for d in dims}
    out = {}
    for flat, val in j["value"].items():
        n = int(flat)
        coords = {}
        for d, sz in reversed(list(zip(dims, sizes))):
            coords[d] = idx_maps[d][n % sz]
            n //= sz
        out[tuple(coords[d] for d in dims)] = val
    return out


nonf = json.loads((EXT / "PL_eurostat_hsw_n2_01.json").read_text(encoding="utf-8"))
fatal = json.loads((EXT / "PL_eurostat_hsw_n2_02.json").read_text(encoding="utf-8"))
NF = decode_eurostat(nonf)
FT = decode_eurostat(fatal)

# -------- main dataset: read the built main-series panel for GUS values
def read_csv(name):
    with (PANELS / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


main_rows = read_csv("pl_main_series_2010_2025.csv")
main_by_year = {int(r["year"]): r for r in main_rows}
gus_rates = {2021: 4.75, 2022: 4.76, 2023: 4.85, 2024: 4.74, 2025: 4.73}

rows = []
for y in (2021, 2022, 2023, 2024):
    g = main_by_year[y]
    g_inj, g_fat, g_ser = int(g["injured"]), int(g["fatal"]), int(g["serious"])
    g_nonf = g_inj - g_fat
    e_nf = NF.get(("A", "NR", "TOTAL", "T", "PL", str(y)))
    e_nf_rate = NF.get(("A", "RT_INC", "TOTAL", "T", "PL", str(y)))
    e_f = FT.get(("A", "NR", "TOTAL", "PL", str(y)))
    e_f_rate = FT.get(("A", "RT_INC", "TOTAL", "PL", str(y)))
    diff_nf = e_nf - g_nonf
    rows.append([y, g_inj, g_fat, g_nonf, e_nf, e_f, diff_nf, round(diff_nf / g_nonf * 100, 3),
                 diff_nf + (e_f - g_fat), gus_rates[y], round(gus_rates[y] * 100, 2),
                 e_nf_rate, e_f_rate, round(e_nf_rate + e_f_rate, 2),
                 round((gus_rates[y] * 100) - (e_nf_rate + e_f_rate), 2),
                 round(((gus_rates[y] * 100) / (e_nf_rate + e_f_rate) - 1) * 100, 2)])
m1 = write_csv("pl_external_esaw_gus_2021_2024.csv",
               ["year", "gus_injured_total", "gus_fatal", "gus_nonfatal", "esaw_nonfatal_nr", "esaw_fatal_nr",
                "diff_nonfatal_nr", "diff_nonfatal_pct", "diff_total_incl_fatal_nr",
                "gus_rate_per_1000", "gus_rate_per_100k", "esaw_nonfatal_rate_per_100k", "esaw_fatal_rate_per_100k",
                "esaw_total_rate_per_100k", "rate_diff_gus_minus_esaw_per_100k", "rate_ratio_gus_over_esaw_pct"], rows)

# -------- denominator recheck
# GUS employed persons as of 31 December (Poland)
# 2022: 15,168,969 persons (GUS Pracujący w gospodarce narodowej w 2022 roku, Tabl.1 Poland)
# 2023: 15,142,530 persons (GUS Pracujący w gospodarce narodowej w 2023 roku, Tabl.3 Poland)
# 2024: 15,169.7 thousand (GUS signal 29.05.2025: 15169,7 tys.)
# 2025: 15,125.0 thousand (GUS signal 28.05.2026: 15125,0 tys.)
wb22 = openpyxl.load_workbook(EMP / "PL_GUS_pracujacy_2022_tablice.xlsx", read_only=True, data_only=True)
ws = wb22["Tabl. 1"]
emp2022 = None
for r in ws.iter_rows(min_row=1, max_row=20, max_col=12, values_only=True):
    if r[0] is not None and str(r[0]).strip() == "0000000":
        vals = [num(x) for x in r]
        nums = [v for v in vals if v is not None]
        # row 0000000 Poland, o sex: 15168969
        for v in nums:
            if v and v > 1_000_000:
                emp2022 = int(round(v))
                break
        break
wb23 = openpyxl.load_workbook(EMP / "PL_GUS_pracujacy_2023.xlsx", read_only=True, data_only=True)
ws = wb23["Tabl. 3"]
emp2023 = None
for r in ws.iter_rows(min_row=1, max_row=12, max_col=12, values_only=True):
    if r[0] is not None and str(r[0]).strip() == "0000000":
        emp2023 = int(round(num(r[8])))
        break
# parse PDF sentences for 2024 and 2025
txt24 = re.sub(r"\s+", " ", "".join(pg.get_text() for pg in pymupdf.open(EMP / "PL_GUS_pracujacy_dec2024.pdf")))
txt25 = re.sub(r"\s+", " ", "".join(pg.get_text() for pg in pymupdf.open(EMP / "PL_GUS_pracujacy_dec2025.pdf")))
m24 = re.search(r"15169,7 tys", txt24)
m25 = re.search(r"15125,0 tys", txt25)
assert m24 and m25, (bool(m24), bool(m25))
emp2024 = 15_169_700
emp2025 = 15_125_000
assert emp2022 == 15168969, emp2022
assert emp2023 == 15142530, emp2023
den_rows = []
for y, prev, curr, cnt, rate in [
    (2023, emp2022, emp2023, 68663, 4.85),
    (2024, emp2023, emp2024, 67000, 4.74),
    (2025, emp2024, emp2025, 66733, 4.73),
]:
    avg = (prev + curr) / 2
    mid = cnt / rate * 1000
    lo = cnt / (rate + 0.005) * 1000
    hi = cnt / (rate - 0.005) * 1000
    gap = avg - mid
    den_rows.append([y, cnt, rate, round(mid, 1), round(lo, 1), round(hi, 1), prev, curr, round(avg, 1),
                     round(gap, 1), round(gap / avg * 100, 3), round(gap / mid * 100, 3)])
m2 = write_csv("pl_denominator_recheck_2023_2025.csv",
               ["year", "injured_total", "published_rate_per_1000", "implied_employed_mid", "implied_employed_lower",
                "implied_employed_upper", "gus_employed_31dec_prev", "gus_employed_31dec_curr", "gus_employed_average",
                "gap_gus_avg_minus_implied_mid", "gap_pct_of_gus_avg", "gap_pct_of_implied_mid"], den_rows)

# -------- ESAW vs GUS by NACE section 2024
wb25 = openpyxl.load_workbook(SRC / "PL_GUS_2025_tablice.xlsx", read_only=True, data_only=True)
wb24 = openpyxl.load_workbook(SRC / "PL_GUS_2024_tablice.xlsx", read_only=True, data_only=True)
ws1 = wb25["tabl.1"]
# GUS sections (A..S order) from tabl.1 2024 rows: we can use sections panel
sec_panel = read_csv("pl_sections_2024_2025.csv")
sec2024 = {r["section_pl"]: r for r in sec_panel if r["year"] == "2024"}
letters = list("ABCDEFGHIJKLMNOPQRS")
sec_names = list(sec2024.keys())
assert len(sec_names) == 19, len(sec_names)
sec_rows = []
for letter, name in zip(letters, sec_names):
    g = sec2024[name]
    g_inj = int(float(g["injured"])) if g["injured"] else 0
    g_fat = int(float(g["fatal"])) if g["fatal"] else 0
    g_nonf = g_inj - g_fat
    g_rate = float(g["rate_total_per_1000"])
    e_nf = NF.get(("A", "NR", letter, "T", "PL", "2024"))
    e_nf_rate = NF.get(("A", "RT_INC", letter, "T", "PL", "2024"))
    e_f = FT.get(("A", "NR", letter, "PL", "2024"))
    e_f_rate = FT.get(("A", "RT_INC", letter, "PL", "2024"))
    ratio = round(e_nf / g_nonf, 4) if e_nf is not None and g_nonf else None
    sec_rows.append([letter, name, g_en := g["section_en"], g_inj, g_fat, g_nonf, g_rate, round(g_rate * 100, 2),
                     e_nf, e_nf_rate, round(e_nf_rate / 100, 3) if e_nf_rate is not None else None,
                     e_f, e_f_rate, ratio,
                     round(e_nf - g_nonf, 0), round((e_nf - g_nonf) / g_nonf * 100, 2) if g_nonf else None])
m3 = write_csv("pl_esaw_section_2024.csv",
               ["nace_section", "section_pl", "section_en", "gus_total_injured", "gus_fatal", "gus_nonfatal",
                "gus_rate_total_per_1000", "gus_rate_total_per_100k", "esaw_nonfatal_nr", "esaw_nonfatal_rate_per_100k",
                "esaw_nonfatal_rate_per_1000", "esaw_fatal_nr", "esaw_fatal_rate_per_100k", "ratio_esaw_nonfatal_over_gus_nonfatal",
                "diff_nonfatal_nr", "diff_nonfatal_pct"], sec_rows)

# rank correlations
xs_g = [float(r[6]) for r in sec_rows]
xs_e = [float(r[9]) for r in sec_rows]
rho_nf, p_nf = spearmanr(xs_g, xs_e)
xs_gf = [float(r[7]) for r in sec_rows]
xs_ef = [float(r[12]) + (float(r[9]) or 0) for r in sec_rows]
rho_tot, p_tot = spearmanr(xs_gf, xs_ef)

# -------- save external metadata
meta = {
    "panels": {
        "pl_external_esaw_gus_2021_2024.csv": m1,
        "pl_denominator_recheck_2023_2025.csv": m2,
        "pl_esaw_section_2024.csv": m3,
    },
    "eurostat": {
        "hsw_n2_01_updated": nonf.get("updated"), "hsw_n2_02_updated": fatal.get("updated"),
        "hsw_n2_01_label": nonf.get("label"), "hsw_n2_02_label": fatal.get("label"),
    },
    "spearman_2024": {
        "nonfatal_rate_gus_vs_esaw": {"rho": round(float(rho_nf), 4), "p": float(p_nf)},
        "total_rate_gus_vs_esaw": {"rho": round(float(rho_tot), 4), "p": float(p_tot)},
    },
    "gus_employed": {"2022": emp2022, "2023": emp2023, "2024": emp2024, "2025": emp2025},
    "gus_rates": gus_rates,
}
(OUT / "stage2_pl_external_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(meta, ensure_ascii=False, indent=1))
for fn in ["pl_external_esaw_gus_2021_2024.csv", "pl_denominator_recheck_2023_2025.csv", "pl_esaw_section_2024.csv"]:
    print("=====", fn)
    print((OUT / fn).read_text(encoding="utf-8")[:1600])
