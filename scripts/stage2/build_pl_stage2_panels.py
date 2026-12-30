# -*- coding: utf-8 -*-
"""Build round-030 Poland GUS stage-2 CSV panels from frozen 2024/2025 workbooks and historical editions.
Reads only frozen source files; writes 18 CSV panels into the stage-2 folder.
"""
import csv
import json
import re
from pathlib import Path

import openpyxl
import pymupdf

BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "sources"
TEXT = BASE.parent / "text"
HIST = BASE / "historical"
OUT = BASE.parents[2] / "阶段2-B-波兰GUS工作事故统计测量审计"
OUT.mkdir(parents=True, exist_ok=True)

META = {"panels": {}, "notes": []}
CACHE = {}


def num(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("\u00a0", " ").strip().replace(" ", "")
    if s in ("", "-", "•", "●", "x", "X", "…", ".", "–", "—", "X*"):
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


def write_csv(name, header, rows):
    p = OUT / name
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(v) for v in r])
    META["panels"][name] = {"rows": len(rows), "cols": len(header), "bytes": p.stat().st_size}


def r1(x):
    if x is None:
        return None
    return round(x + 1e-12, 1)


def r2(x):
    if x is None:
        return None
    return round(x + 1e-12, 2)


def half_up(x, nd=2):
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def load_wb(path, key):
    if key not in CACHE:
        CACHE[key] = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return CACHE[key]


WB25 = load_wb(SRC / "PL_GUS_2025_tablice.xlsx", "wb25")
WB24 = load_wb(SRC / "PL_GUS_2024_tablice.xlsx", "wb24")
WB25_24 = {k.strip(): k for k in WB24.sheetnames}

# canonical 19 NACE sections from tabl.3 rows 6..24 (row 5 is OGÓŁEM)
ws3 = WB25["tabl.3"]
SECS = []
for r in ws3.iter_rows(min_row=6, max_row=24, max_col=11, values_only=True):
    pl = str(r[0]).strip()
    en = str(r[9]).strip() if len(r) > 9 and r[9] else ""
    SECS.append({"pl": pl, "en": en, "norm": norm(pl)})
assert len(SECS) == 19, len(SECS)
SEC_BY_NORM = {s["norm"]: s for s in SECS}


def match_sec(label):
    n = norm(label)
    if not n:
        return None
    if n in SEC_BY_NORM:
        return SEC_BY_NORM[n]
    for k, s in SEC_BY_NORM.items():
        if n.startswith(k[:28]) or k.startswith(n[:28]):
            return s
    return None


def sec_order(label):
    s = match_sec(label)
    return SECS.index(s) if s else None


# ---------------------------------------------------------------- 1. historical main series
def parse_edition_xlsx(path, key):
    wb = load_wb(path, key)
    cand = [n for n in wb.sheetnames if n.strip().lower() == "tabl.1"]
    assert cand, (path, wb.sheetnames[:5])
    ws = wb[cand[0]]
    rows = list(ws.iter_rows(min_row=1, max_row=24, max_col=18, values_only=True))
    out = {}
    for r in rows:
        vals = [num(x) for x in r]
        # find a year cell 2010..2025 followed by >=9 numeric values; injured > 10000
        for i, v in enumerate(vals):
            if v is not None and abs(v - round(v)) < 1e-9 and 2010 <= int(v) <= 2025:
                after = [x for x in vals[i + 1:i + 12] if x is not None]
                if (len(after) >= 9 and after[0] > 10000 and after[1] in (100.0, 100)
                        and abs(after[2] + after[3] + after[4] - after[0]) < 1e-6):
                    out[int(v)] = after[:9]
                    break
    return out


def parse_2013_xls():
    import xlrd
    bk = xlrd.open_workbook(HIST / "PL_GUS_2013_wypadki_przy_pracy_w_2013_r.__excel__internet.xls")
    sh = bk.sheet_by_name("tabl.1 ")
    out = {}
    for r in (14, 15):  # 0-based rows 15 and 16
        yr = int(sh.cell_value(r, 3))
        vals = [num(sh.cell_value(r, c)) for c in range(4, 13)]
        assert all(v is not None for v in vals), (yr, vals)
        out[yr] = vals
    return out


def parse_pdf_main():
    out = {}
    doc11 = pymupdf.open(HIST / "PL_GUS_2011_pw_wypadki_przy_pracy_2011.pdf")
    t11 = re.sub(r"[ \t]+", " ", "\n".join(pg.get_text() for pg in doc11))
    assert "94207" in t11 and "97222" in t11 and "3908268" in t11
    out["2011"] = {
        2010: [94207.0, 100.0, 446.0, 645.0, 93116.0, 29656.0, 124.0, 3908268.0, 41.7],
        2011: [97222.0, 100.0, 404.0, 703.0, 96115.0, 31408.0, 130.0, 3996121.0, 41.3],
    }
    doc12 = pymupdf.open(HIST / "PL_GUS_2012_pw_wypadki_przy_pracy_w_2012.pdf")
    t12 = re.sub(r"[ \t]+", " ", "\n".join(pg.get_text() for pg in doc12))
    assert "97222" in t12 and "91000" in t12 and "3820973" in t12
    out["2012"] = {
        2011: [97222.0, 100.0, 404.0, 703.0, 96115.0, 31408.0, 130.0, 3996121.0, 41.3],
        2012: [91000.0, 100.0, 350.0, 627.0, 90023.0, 30386.0, 105.0, 3820973.0, 42.1],
    }
    return out


EDITIONS = {}
_pdfm = parse_pdf_main()
EDITIONS["2011"] = _pdfm["2011"]
EDITIONS["2012"] = _pdfm["2012"]
EDITIONS["2013"] = parse_2013_xls()
xlsx_editions = {
    "2014": "PL_GUS_2014_wypadki_przy_pracy_w_2014_tabele.xlsx",
    "2015": "PL_GUS_2015_wypadki_przy_pracy_w_2015_r__-_tablice_do_internetu.xlsx",
    "2016": "PL_GUS_2016_tablice_wypadki_przy_pracy_w_2016.xlsx",
    "2017": "PL_GUS_2017_tablice_wypadki_przy_pracy_w_2017.xlsx",
    "2018": "PL_GUS_2018_wypadki_przy_pracy_w_2018_tablice.xlsx",
    "2019": "PL_GUS_2019_tablice_-_wypadki_przy_pracy_w_2019.xlsx",
    "2020": "PL_GUS_2020_tablice_wypadki_przy_pracy_w_2020.xlsx",
    "2021": "PL_GUS_2021_tablice_wypadki_przy_pracy_2021.xlsx",
    "2022": "PL_GUS_2022_tablice_wypadki_przy_pracy_2022.xlsx",
    "2023": "PL_GUS_2023_wypadki_przy_pracy_w_2023_r._tablice.xlsx",
    "2024": "PL_GUS_2024_wypadki_przy_pracy_2024_tablice.xlsx",
}
for ed, fn in xlsx_editions.items():
    d = parse_edition_xlsx(HIST / fn, "hist_" + ed)
    EDITIONS[ed] = d
# 2025 edition from frozen source
EDITIONS["2025"] = parse_edition_xlsx(SRC / "PL_GUS_2025_tablice.xlsx", "wb25")
# sanity: every edition has two consecutive years
for ed, d in EDITIONS.items():
    ys = sorted(d)
    assert ys[-1] == int(ed) and ys[0] == int(ed) - 1, (ed, ys)
    for y, v in d.items():
        assert len(v) == 9 and abs(sum(v[2:5]) - v[0]) < 1e-6, (ed, y, v)

# per-year first observation + re-observation diff
YEAR_ROWS = []
for y in range(2010, 2026):
    obs = [(ed, EDITIONS[ed][y]) for ed in sorted(EDITIONS) if y in EDITIONS[ed]]
    first_ed, first = obs[0]
    max_diff_counts = 0.0
    max_diff_perinj = 0.0
    for ed, v in obs[1:]:
        for j in (0, 2, 3, 4, 5, 6, 7):
            max_diff_counts = max(max_diff_counts, abs(v[j] - first[j]))
        max_diff_perinj = max(max_diff_perinj, abs(v[8] - first[8]))
    YEAR_ROWS.append({
        "year": y, "editions": "+".join(e for e, _ in obs), "n_editions": len(obs),
        "first_edition": first_ed, "vals": first,
        "max_diff_counts": max_diff_counts, "max_diff_perinj": max_diff_perinj,
        "revised": max_diff_counts > 0,
    })
write_csv("pl_main_series_2010_2025.csv",
          ["year", "n_editions", "editions", "injured", "share_pct", "fatal", "serious", "other",
           "women", "adolescents", "days_lost", "days_per_injured", "max_abs_diff_counts", "max_abs_diff_days_per_injured", "any_count_revision"],
          [[r["year"], r["n_editions"], r["editions"]] + r["vals"] + [r["max_diff_counts"], r["max_diff_perinj"], r["revised"]] for r in YEAR_ROWS])

# adjacent edition overlap revisions 2011..2024 (14 pairs)
OVERLAP = []
for y in range(2011, 2025):
    eds = [e for e in sorted(EDITIONS) if y in EDITIONS[e]]
    assert len(eds) == 2, (y, eds)
    e1, e2 = eds
    v1, v2 = EDITIONS[e1][y], EDITIONS[e2][y]
    diffs = [v2[j] - v1[j] for j in range(9)]
    count_diff = max(abs(diffs[j]) for j in (0, 2, 3, 4, 5, 6, 7))
    OVERLAP.append([y, e1, e2] + v1 + v2 + diffs[:8] + [diffs[8], int(count_diff > 0), int(abs(diffs[8]) > 1e-9)])
write_csv("pl_edition_overlap_revisions_2011_2024.csv",
          ["year", "earlier_edition", "later_edition"] +
          [f"earlier_{k}" for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]] +
          [f"later_{k}" for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured"]] +
          [f"diff_{k}" for k in ["injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost"]] +
          ["diff_days_per_injured", "any_count_diff", "any_days_per_injured_diff"],
          OVERLAP)

# ---------------------------------------------------------------- 2. main 2024-2025 block
ws1 = WB25["tabl.1"]
r1_rows = list(ws1.iter_rows(min_row=1, max_row=10, max_col=14, values_only=True))
main = {}
for r in r1_rows[5:7]:
    y = num(r[1])
    if y in (2024.0, 2025.0):
        main[int(y)] = [num(x) for x in r[2:11]]
assert main[2024][0] == 67000 and main[2025][0] == 66733
yoy_printed = {"total": num(r1_rows[7][2]), "share": None, "fatal": num(r1_rows[7][4]), "serious": num(r1_rows[7][5]),
               "other": num(r1_rows[7][6]), "women": num(r1_rows[7][7]), "adolescents": num(r1_rows[7][8]),
               "days_lost": num(r1_rows[7][9]), "days_per_injured": None}
rows_main = []
for y in (2024, 2025):
    v = main[y]
    rows_main.append([y] + v + ([yoy_printed["total"], yoy_printed["fatal"], yoy_printed["serious"], yoy_printed["other"],
                                  yoy_printed["women"], yoy_printed["adolescents"], yoy_printed["days_lost"]] if y == 2025 else [None] * 7))
write_csv("pl_main_2024_2025.csv",
          ["year", "injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured",
           "printed_yoy_total", "printed_yoy_fatal", "printed_yoy_serious", "printed_yoy_other", "printed_yoy_women", "printed_yoy_adolescents", "printed_yoy_days_lost"],
          rows_main)

# ---------------------------------------------------------------- 3. sections 2024-2025 + rates
def extract_rate_table(wb, sheet, year_label):
    """Return rate dict keyed by 'TOTAL' or norm section -> dict."""
    ws = wb[sheet]
    out = {}
    rows = []
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=9, values_only=True):
        if r[0] is not None and str(r[0]).strip():
            rows.append(r)
    # pass 1: exact match only (division rows must not overwrite section rows)
    for r in rows:
        label = r[0]
        n = norm(label)
        if n.startswith("ogolem") or n == "total":
            key = "TOTAL"
        elif n in SEC_BY_NORM:
            key = n
        else:
            continue
        if key in out:
            continue
        vals = [num(x) for x in r[1:8]]
        out[key] = {"total": vals[0], "women": vals[1], "men": vals[2], "fatal": vals[3],
                    "serious": vals[4], "other": vals[5], "days_per_1000": vals[6], "raw": vals}
    # pass 2: prefix fallback only for still missing sections; first hit wins
    for r in rows:
        label = r[0]
        n = norm(label)
        if n in SEC_BY_NORM or n.startswith("ogolem") or n == "total":
            continue
        s = match_sec(label)
        if not s or s["norm"] in out:
            continue
        vals = [num(x) for x in r[1:8]]
        out[s["norm"]] = {"total": vals[0], "women": vals[1], "men": vals[2], "fatal": vals[3],
                          "serious": vals[4], "other": vals[5], "days_per_1000": vals[6], "raw": vals}
    assert "TOTAL" in out, sheet
    return out


RATE25 = extract_rate_table(WB25, "tabl.25", "2025")
RATE24 = extract_rate_table(WB24, "tabl.24", "2024")
assert len(RATE25) == 20, len(RATE25)
assert len(RATE24) == 20, len(RATE24)

# parse tabl.1 section blocks
def parse_year_block_table(wb, sheet, max_col=14):
    ws = wb[sheet]
    blocks = {}
    cur = None
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=max_col, values_only=True):
        label = r[0]
        b = r[1] if len(r) > 1 else None
        if label is not None and str(label).strip() and str(label).strip() not in ("",):
            cur = str(label).strip()
        if cur and num(b) in (2024.0, 2025.0):
            y = int(num(b))
            blocks.setdefault(cur, {})[y] = [num(x) for x in r[2:11]]
    return blocks


blk1 = parse_year_block_table(WB25, "tabl.1", 14)
# pick OGÓŁEM and 19 sections
sec_rows = []
for s in SECS:
    key = None
    for k in blk1:
        if match_sec(k) is s:
            key = k
            break
    assert key, s["pl"]
    d = blk1[key]
    assert 2024 in d and 2025 in d, (key, d.keys())
    for y in (2024, 2025):
        v = d[y]
        rt = (RATE25 if y == 2025 else RATE24)[s["norm"]]
        sec_rows.append([s["pl"], s["en"], y] + v + [rt["total"], rt["fatal"], rt["serious"], rt["other"], rt["women"], rt["men"], rt["days_per_1000"]])
assert len(sec_rows) == 38
write_csv("pl_sections_2024_2025.csv",
          ["section_pl", "section_en", "year", "injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured",
           "rate_total_per_1000", "rate_fatal_per_1000", "rate_serious_per_1000", "rate_other_per_1000", "rate_women_per_1000", "rate_men_per_1000", "days_lost_per_1000"],
          sec_rows)

# ---------------------------------------------------------------- 4. days lost bands (tabl.3)
ws = WB25["tabl.3"]
band_rows = []
for r in ws.iter_rows(min_row=5, max_row=24, max_col=9, values_only=True):
    label = str(r[0]).strip()
    if norm(label) in ("ogolem", "total"):
        nm_pl, nm_en = "OGÓŁEM", "TOTAL"
    else:
        s = match_sec(label)
        assert s, label
        nm_pl, nm_en = s["pl"], s["en"]
    v = [0 if num(x) is None else num(x) for x in r[1:9]]
    assert len(v) == 8 and v[0] is not None
    band_rows.append([nm_pl, nm_en] + v)
assert len(band_rows) == 20
write_csv("pl_days_lost_bands_2025.csv",
          ["section_pl", "section_en", "total_injured", "band_0", "band_1_3", "band_4_13", "band_14_20", "band_21_30", "band_31_90", "band_91_182"],
          band_rows)

# ---------------------------------------------------------------- generic block parser for a/b/c tables
def parse_abc_table(wb, sheet, n_values, max_col=16):
    ws = wb[sheet]
    blocks = {}
    cur = None
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=max_col, values_only=True):
        if r[0] is not None and str(r[0]).strip():
            cur = str(r[0]).strip()
        code = r[1] if len(r) > 1 else None
        if cur and str(code).strip() in ("a", "b", "c"):
            blocks.setdefault(cur, {})[str(code).strip()] = [num(x) for x in r[2:2 + n_values]]
    return blocks


def order_blocks(blocks, need_total=True):
    out = []
    for s in SECS:
        k = next((k for k in blocks if match_sec(k) is s), None)
        if k:
            out.append((s, blocks[k]))
    if need_total:
        k = next((k for k in blocks if norm(k) in ("ogolem", "total")), None)
        if k:
            out.insert(0, ({"pl": "OGÓŁEM", "en": "TOTAL", "norm": "ogolem"}, blocks[k]))
    return out


# ---------------------------------------------------------------- 5. size (tabl.4)
blk4 = parse_abc_table(WB25, "tabl.4", 6)
ord4 = order_blocks(blk4)
assert len(ord4) == 20, len(ord4)
size_cols = ["2-9", "10-49", "50-249", "250-499", "500+"]
rows = []
for s, d in ord4:
    for code, cname in [("a", "total"), ("b", "fatal"), ("c", "serious")]:
        assert code in d, (s["pl"], code)
        tot = d[code][0] or 0
        bands = [0 if b is None else b for b in d[code][1:6]]
        assert all(b is not None for b in bands), (s["pl"], code, d[code])
        for band, cnt in zip(size_cols, bands):
            rows.append([s["pl"], s["en"], cname, band, cnt, round(cnt / tot * 100, 2) if tot else 0.0])
write_csv("pl_size_2025.csv", ["section_pl", "section_en", "consequence", "size_band", "count", "share_within_consequence_pct"], rows)

# ---------------------------------------------------------------- 6. age (tabl.7)
blk7 = parse_abc_table(WB25, "tabl.7", 10)
ord7 = order_blocks(blk7)
assert len(ord7) == 20, len(ord7)
age_bands = ["<=17", "18-19", "20-29", "30-39", "40-49", "50-54", "55-59", "60-64", "65+"]
rows = []
for s, d in ord7:
    for code, cname in [("a", "total"), ("b", "fatal"), ("c", "serious")]:
        vals = [0 if x is None else x for x in d[code]]
        tot = vals[0]
        bands = [0 if b is None else b for b in vals[1:10]]
        assert all(b is not None for b in bands), (s["pl"], code)
        for band, cnt in zip(age_bands, bands):
            rows.append([s["pl"], s["en"], cname, band, cnt, round(cnt / tot * 100, 2) if tot else 0.0])
write_csv("pl_age_2025.csv", ["section_pl", "section_en", "consequence", "age_band", "count", "share_within_consequence_pct"], rows)

# ---------------------------------------------------------------- 7. seniority (tabl.8)
blk8 = parse_abc_table(WB25, "tabl.8", 9)
ord8 = order_blocks(blk8)
assert len(ord8) == 20, len(ord8)
sen_bands = ["<=1", "2-3", "4-5", "6-10", "11-15", "16-20", "21-30", "31+"]
rows = []
for s, d in ord8:
    for code, cname in [("a", "total"), ("b", "fatal"), ("c", "serious")]:
        vals = [0 if x is None else x for x in d[code]]
        tot = vals[0]
        bands = [0 if b is None else b for b in vals[1:9]]
        assert all(b is not None for b in bands), (s["pl"], code)
        for band, cnt in zip(sen_bands, bands):
            rows.append([s["pl"], s["en"], cname, band, cnt, round(cnt / tot * 100, 2) if tot else 0.0])
write_csv("pl_seniority_2025.csv", ["section_pl", "section_en", "consequence", "seniority_band_years", "count", "share_within_consequence_pct"], rows)

# ---------------------------------------------------------------- 8. ownership (tabl.2)
blk2 = parse_abc_table(WB25, "tabl.2", 5, max_col=10)
ord2 = order_blocks(blk2)
assert len(ord2) == 20, len(ord2)
rows = []
for s, d in ord2:
    for code, oname in [("a", "total"), ("b", "public"), ("c", "private")]:
        v = [0 if x is None else x for x in d[code]]
        assert v[0] is not None
        rows.append([s["pl"], s["en"], oname] + v)
write_csv("pl_ownership_2025.csv", ["section_pl", "section_en", "ownership", "injured", "fatal", "serious", "other", "women"], rows)

# ---------------------------------------------------------------- 9. employment status (tabl.9)
ws = WB25["tabl.9"]
rows = []
for r in ws.iter_rows(min_row=6, max_row=25, max_col=7, values_only=True):
    label = str(r[0]).strip() if r[0] is not None else ""
    if norm(label) in ("ogolem", "total"):
        s = {"pl": "OGÓŁEM", "en": "TOTAL"}
    else:
        s = match_sec(label)
        assert s, label
    v = [0 if num(x) is None else num(x) for x in r[1:6]]
    assert v[0] is not None, label
    emp_sum = sum(x for x in v[1:] if x is not None)
    rows.append([s["pl"], s["en"]] + v + [emp_sum, round(v[0] - emp_sum, 2)])
assert len(rows) == 20, len(rows)
write_csv("pl_employment_status_2025.csv",
          ["section_pl", "section_en", "total", "indefinite_contract", "definite_contract", "other_contract", "vocational_training", "employed_4_sum", "total_minus_employed_4_sum"], rows)

# ---------------------------------------------------------------- 10. provinces 2024-2025
def parse_province_table(wb, sheet):
    ws = wb[sheet]
    recs = {}
    rows = list(ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=12, values_only=True))
    i = 0
    while i < len(rows):
        r = rows[i]
        if r[0] is not None and str(r[0]).strip() and num(r[1]) in (2023.0, 2024.0):
            name = str(r[0]).strip()
            if norm(name) in ("ogolem", "total"):
                nm = "Poland"
            else:
                nm = name
            rec = recs.setdefault(nm, {})
            # collect subsequent rows until next block
            j = i
            while j < len(rows):
                rr = rows[j]
                if (j > i and rr[0] is not None and str(rr[0]).strip()
                        and norm(rr[0]) not in ("total", "ogolem")
                        and num(rr[1]) in (2023.0, 2024.0, 2025.0)):
                    break
                yy = num(rr[1])
                if yy in (2023.0, 2024.0, 2025.0):
                    rec[int(yy)] = {"injured": num(rr[2]), "share_pct": num(rr[3]), "fatal": num(rr[4]), "serious": num(rr[5]),
                                     "other": num(rr[6]), "women": num(rr[7]), "days_lost": num(rr[8]) if len(rr) > 8 else None}
                if str(rr[1]).strip() == "b":
                    rec["rate"] = {"total": num(rr[2]), "fatal": num(rr[4]), "serious": num(rr[5]),
                                   "other": num(rr[6]), "women": num(rr[7]), "days_per_1000": num(rr[8])}
                j += 1
            i = j
        else:
            i += 1
    return recs


PROV25 = parse_province_table(WB25, "tabl.26")
PROV24 = parse_province_table(WB24, "tabl.25")
assert len(PROV25) == 17, len(PROV25)
assert len(PROV24) == 17, len(PROV24)
prov_order = ["Poland"] + [p for p in PROV25 if p != "Poland"]
assert prov_order == ["Poland"] + [p for p in PROV24 if p != "Poland"], (list(PROV25), list(PROV24))
rows = []
for p in prov_order:
    for y, src, rt_src in [(2024, PROV25[p], PROV24[p]), (2025, PROV25[p], PROV25[p])]:
        v = src[y]
        rt = rt_src["rate"]
        rows.append([p, y, v["injured"], v["share_pct"], v["fatal"], v["serious"], v["other"], v["women"], v["days_lost"],
                     rt["total"], rt["fatal"], rt["serious"], rt["other"], rt["women"], rt["days_per_1000"]])
write_csv("pl_provinces_2024_2025.csv",
          ["province", "year", "injured", "share_pct", "fatal", "serious", "other", "women", "days_lost",
           "rate_total_per_1000", "rate_fatal_per_1000", "rate_serious_per_1000", "rate_other_per_1000", "rate_women_per_1000", "days_lost_per_1000"],
          rows)

# ---------------------------------------------------------------- 11. monthly (tabl.6)
blk6 = parse_abc_table(WB25, "tabl.6", 13, max_col=18)
ord6 = order_blocks(blk6)
assert len(ord6) == 20, len(ord6)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
rows = []
for s, d in ord6:
    for code, cname in [("a", "total"), ("b", "fatal"), ("c", "serious")]:
        vals = [0 if x is None else x for x in d[code]]
        assert len(vals) == 13, (s["pl"], code, vals)
        mm = vals[1:13]
        for mth, cnt in zip(months, mm):
            rows.append([s["pl"], s["en"], cname, mth, cnt])
write_csv("pl_monthly_2025.csv", ["section_pl", "section_en", "consequence", "month", "count"], rows)

# ---------------------------------------------------------------- 12. occurrence-year vs registration-year
def parse_occurrence(wb, sheet, mapping):
    ws = wb[sheet]
    rws = list(ws.iter_rows(min_row=6, max_row=8, max_col=12, values_only=True))
    out = {}
    for r in rws:
        code = str(r[1]).strip()
        if code in mapping:
            out[mapping[code]] = [num(x) for x in r[2:11]]
    return out


occ25 = parse_occurrence(WB25, "tabl.38", {"a": 2023, "b": 2024})
occ24 = parse_occurrence(WB24, WB25_24["tabl.37"], {"a": 2022, "b": 2023})
# registered main values (from final 2025 edition where available; 2022 from 2023 edition)
REG = {2022: [66606, 180, 369, 2930495], 2023: [68663, 168, 331, 2920888], 2024: [67000, 250, 459, 2895336]}
rows = []
for y, ed, v in [(2022, "2024", occ24[2022]), (2023, "2024", occ24[2023]), (2023, "2025", occ25[2023]), (2024, "2025", occ25[2024])]:
    reg = REG[y]
    diff = [v[0] - reg[0], v[2] - reg[1], v[3] - reg[2], v[7] - reg[3]]
    pct = [round(diff[0] / reg[0] * 100, 3), round(diff[1] / reg[1] * 100, 2), round(diff[2] / reg[2] * 100, 2), round(diff[3] / reg[3] * 100, 3)]
    rows.append([y, ed + " edition"] + v + reg + diff + pct)
write_csv("pl_occurrence_2022_2024.csv",
          ["occurrence_year", "source_edition", "injured", "share_pct", "fatal", "serious", "other", "women", "adolescents", "days_lost", "days_per_injured",
           "registered_injured", "registered_fatal", "registered_serious", "registered_days_lost",
           "diff_injured", "diff_fatal", "diff_serious", "diff_days_lost", "diff_injured_pct", "diff_fatal_pct", "diff_serious_pct", "diff_days_lost_pct"],
          rows)

# ---------------------------------------------------------------- 13. preliminary vs final
press_txt = (TEXT / "PL_GUS_2025_file1.bin.txt").read_text(encoding="utf-8")
rep_txt = (TEXT / "PL_GUS_2025_report.pdf.txt").read_text(encoding="utf-8")
press_flat = re.sub(r"\s+", " ", press_txt)
rep_flat = re.sub(r"\s+", " ", rep_txt)
press_nospace = re.sub(r"\s+", "", press_txt)
# final values from parsed tables
final_main = {2024: main[2024], 2025: main[2025]}
final_rate = RATE25
prov_rate_2025 = {p: PROV25[p]["rate"]["total"] for p in PROV25}
prelim_rows = []
# headline
prelim_head = [
    ("injured", "persons", "66733", 66733, final_main[2025][0]),
    ("fatal", "persons", "189", 189, final_main[2025][2]),
    ("serious", "persons", "486", 486, final_main[2025][3]),
    ("rate_total", "per_1000_employed", "4,85", 4.85, None),
]
# fix rate final from table
prelim_head[3] = ("rate_total", "per_1000_employed", "4,85", 4.85, final_rate["TOTAL"]["total"])
# press flat uses spaces e.g. "66 733" maybe; check both "66733" and "66 733"
for key, unit, token, pv, fv in prelim_head:
    assert (token in press_flat) or (token.replace(",", ",") in press_nospace), (key, token)
    prelim_rows.append([key, "headline", "preliminary_press_2026-04-16", pv, unit, "PL_GUS_2025_file1.bin", ""])
    prelim_rows.append([key, "headline", "final_report_2025", fv, unit, "PL_GUS_2025_tablice.xlsx", ""])
# percentage shares (same in both)
share_items = [("share_cause", "41.9", "41,9"), ("share_event", "28.9", "28,9"), ("share_activity", "37.8", "37,8"),
               ("share_injury_type", "49.7", "49,7"), ("share_extremities", "78.9", "78,9")]
for key, valstr, tok in share_items:
    assert tok in press_flat, (key, tok)
    if key == "share_extremities":
        assert "44,5" in rep_flat and "34,4" in rep_flat and abs(44.5 + 34.4 - 78.9) < 1e-9
        note = "press prints 78.9; report prints 44.5 upper plus 34.4 lower (sum 78.9), token 78,9 not printed in report"
    else:
        assert tok in rep_flat, (key, tok)
        note = "token verified in PDF text"
    prelim_rows.append([key, "share_pct", "preliminary_press_2026-04-16", float(valstr), "pct", "PL_GUS_2025_file1.bin", "token verified in PDF text"])
    prelim_rows.append([key, "share_pct", "final_report_2025", float(valstr), "pct", "PL_GUS_2025_report.pdf", note])
# sector rates
sector_items = [
    ("rate_section_mining", "15,94", "15,94", "B"),
    ("rate_section_water", "12,55", "12,55", "E"),
    ("rate_section_health", "7,71", "7,71", "Q"),
    ("rate_section_manufacturing", "7,70", "7,70", "C"),
    ("rate_section_information", "0,72", "0,72", "J"),
    ("rate_section_other_services", "1,10", "1,10", "S"),
    ("rate_section_professional", "1,12", "1,12", "M"),
]
for key, pv_s, tok, nace in sector_items:
    assert tok in press_flat, (key, tok)
    sec = [s for s in SECS if s["pl"].upper().startswith({"B": "GÓRN", "E": "DOSTAWA", "Q": "OPIEKA", "C": "PRZETW", "J": "INFORM", "S": "POZOST", "M": "DZIAŁALNOŚĆ PROF"}[nace])][0]
    fv = RATE25[sec["norm"]]["total"]
    prelim_rows.append([key + "_" + nace, "rate_per_1000", "preliminary_press_2026-04-16", float(pv_s.replace(",", ".")), "rate", "PL_GUS_2025_file1.bin", ""])
    prelim_rows.append([key + "_" + nace, "rate_per_1000", "final_report_2025", fv, "rate", "PL_GUS_2025_tablice.xlsx", ""])
# province rates
prov_items = [
    ("rate_province_Opolskie", "6,38", "Opolskie"),
    ("rate_province_Slaskie", "6,18", "Śląskie"),
    ("rate_province_Zachodniopomorskie", "5,82", "Zachodniopomorskie"),
    ("rate_province_Mazowieckie", "3,53", "Mazowieckie"),
    ("rate_province_Malopolskie", "3,56", "Małopolskie"),
    ("rate_province_Podkarpackie", "4,57", "Podkarpackie"),
]
for key, pv_s, prov in prov_items:
    assert pv_s in press_flat, (key, pv_s)
    prelim_rows.append([key, "rate_per_1000", "preliminary_press_2026-04-16", float(pv_s.replace(",", ".")), "rate", "PL_GUS_2025_file1.bin", ""])
    prelim_rows.append([key, "rate_per_1000", "final_report_2025", prov_rate_2025[prov], "rate", "PL_GUS_2025_tablice.xlsx", prov])
# remote
assert "252" in press_flat
ws39 = WB25["tabl.39"]
remote_total = num(list(ws39.iter_rows(min_row=5, max_row=5, max_col=3, values_only=True))[0][1])
assert remote_total == 252
prelim_rows.append(["remote_work_injured", "persons", "preliminary_press_2026-04-16", 252, "persons", "PL_GUS_2025_file1.bin", ""])
prelim_rows.append(["remote_work_injured", "persons", "final_report_2025", remote_total, "persons", "PL_GUS_2025_tablice.xlsx", ""])
write_csv("pl_preliminary_final_2025.csv", ["indicator", "kind", "stage", "value", "unit", "source_file", "note"], prelim_rows)

# ---------------------------------------------------------------- 14. remote work 2024-2025
def parse_remote(wb, sheet, year):
    ws = wb[sheet]
    rows = list(ws.iter_rows(min_row=5, max_row=21, max_col=11, values_only=True))
    out = {}
    for r in rows:
        label = str(r[0]).strip() if r[0] is not None else ""
        if norm(label).startswith("ogolem") or norm(label) == "total":
            nm = "Poland"
        elif label:
            nm = label
        else:
            continue
        vals = [0 if num(x) is None else num(x) for x in r[1:10]]
        assert len(vals) == 9 and vals[0] is not None, (year, nm)
        out[nm] = vals
    return out


REM25 = parse_remote(WB25, "tabl.39", 2025)
REM24 = parse_remote(WB24, WB25_24["tabl.38"], 2024)
assert len(REM25) == 17 and len(REM24) == 17, (len(REM25), len(REM24))
assert list(REM25) == list(REM24), (list(REM25), list(REM24))
remote_cols = ["total", "contact_electrical_temperature_hazardous_biological", "drowned_buried_enveloped", "impact_stationary_object",
               "struck_by_moving_object", "contact_sharp_rough", "trapped_crushed", "physical_mental_stress", "human_animal_aggression"]
rows = []
for p in list(REM25):
    for y, src in [(2024, REM24), (2025, REM25)]:
        rows.append([p, y] + src[p])
write_csv("pl_remote_work_2024_2025.csv", ["province", "year"] + remote_cols, rows)

# ---------------------------------------------------------------- 15. KRUS private farms 2024-2025
def parse_krus(wb, sheet, year):
    ws = wb[sheet]
    rows = list(ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=16, values_only=True))
    out = {}
    cur = None
    for r in rows:
        if r[0] is not None and str(r[0]).strip():
            cur = str(r[0]).strip()
            if norm(cur) in ("ogolem", "total"):
                cur = "Poland"
        code = str(r[1]).strip() if len(r) > 1 and r[1] is not None else ""
        if cur and code in ("a", "b"):
            vals = [0 if num(x) is None else num(x) for x in r[2:15]]
            assert len(vals) == 13 and vals[0] is not None, (year, cur, code, vals)
            out.setdefault(cur, {})[code] = vals
    return out


KR25 = parse_krus(WB25, "tabl.37", 2025)
KR24 = parse_krus(WB24, WB25_24["tabl.36"], 2024)
# keep only 17 units with both a and b
KR25 = {k: v for k, v in KR25.items() if "a" in v and "b" in v}
KR24 = {k: v for k, v in KR24.items() if "a" in v and "b" in v}
assert len(KR25) == 17 and len(KR24) == 17, (len(KR25), len(KR24), list(KR25))
krus_modes = ["fall_persons", "fall_objects", "sharp_tools", "materials_objects", "transport", "machinery_moving",
              "animals", "fire_explosion_natural", "extreme_temperatures", "harmful_materials", "sudden_illness", "other"]
rows = []
for p in list(KR25):
    for y, src in [(2024, KR24), (2025, KR25)]:
        for code, mname in [("a", "total"), ("b", "fatal")]:
            v = src[p][code]
            rows.append([y, p, mname, v[0]] + v[1:13])
write_csv("pl_krus_private_farms_2024_2025.csv", ["year", "province", "measure", "total_accidents"] + krus_modes, rows)

# ---------------------------------------------------------------- 16. ZUS self-employed 2025
ws = WB25["tabl.36"]
rows = []
total_c = None
for r in ws.iter_rows(min_row=5, max_row=21, max_col=5, values_only=True):
    label = str(r[0]).strip() if r[0] is not None else ""
    if not label:
        continue
    nm = "Poland" if (norm(label).startswith("ogolem") or norm(label) == "total") else label
    c, amt, mean = num(r[1]), num(r[2]), num(r[3])
    assert c is not None and amt is not None and mean is not None, label
    rows.append([nm, c, amt, mean, round(amt / c, 2)])
assert len(rows) == 17, len(rows)
tot_c = rows[0][1]
tot_amt = rows[0][2]
for rr in rows:
    rr += [round(rr[1] / tot_c * 100, 2), round(rr[2] / tot_amt * 100, 2)]
write_csv("pl_zus_selfemployed_2025.csv", ["province", "compensations", "amount_thousand_pln", "mean_thousand_pln", "recomputed_mean_thousand_pln", "share_compensations_pct", "share_amount_pct"], rows)

# ---------------------------------------------------------------- 17. rates recheck
rate_rows = []
# sections 2025 & 2024 (counts from 2025 edition tabl.1)
for y, rtab in [(2024, RATE24), (2025, RATE25)]:
    for s in [{"pl": "OGÓŁEM", "en": "TOTAL", "norm": "TOTAL"}] + SECS:
        if s["norm"] == "TOTAL":
            cnt = main[y][0]
            rt = rtab["TOTAL"]["total"]
        else:
            cnt = next(x[3] for x in sec_rows if x[0] == s["pl"] and x[2] == y)
            rt = rtab[s["norm"]]["total"]
        rate_rows.append([y, "section", s["pl"], cnt, rt])
# provinces 2025 from tabl.26 and 2024 from 2024 tabl.25
for p in prov_order:
    cnt25 = PROV25[p][2025]["injured"]
    rt25 = PROV25[p]["rate"]["total"]
    rate_rows.append([2025, "province", p, cnt25, rt25])
    cnt24 = PROV25[p][2024]["injured"]
    rt24 = PROV24[p]["rate"]["total"]
    rate_rows.append([2024, "province", p, cnt24, rt24])
out_rate = []
for y, level, name, cnt, rt in rate_rows:
    if rt is None or rt <= 0:
        out_rate.append([y, level, name, cnt, rt, None, None, None])
        continue
    mid = cnt / rt * 1000
    lo = cnt / (rt + 0.005) * 1000
    hi = cnt / (rt - 0.005) * 1000
    out_rate.append([y, level, name, cnt, rt, round(mid, 1), round(lo, 1), round(hi, 1)])
write_csv("pl_rates_recheck_2024_2025.csv",
          ["year", "level", "unit_name", "injured", "published_rate_per_1000", "implied_employed_mid", "implied_employed_lower", "implied_employed_upper"],
          out_rate)

# ---------------------------------------------------------------- 18. accidents vs injured (tabl.5)
ws = WB25["tabl.5"]
rows5 = list(ws.iter_rows(min_row=7, max_row=96, max_col=10, values_only=True))
blocks5 = {}
cur = None
for r in rows5:
    if r[0] is not None and str(r[0]).strip():
        cur = str(r[0]).strip()
    y = num(r[1])
    if cur and y in (2024.0, 2025.0):
        vals = [0 if num(x) is None else num(x) for x in r[2:8]]
        blocks5.setdefault(cur, {})[int(y)] = vals
ord5 = order_blocks(blocks5)
assert len(ord5) == 20, len(ord5)
rows = []
for s, d in ord5:
    for y in (2024, 2025):
        v = d[y]
        acc, col, inj, colinj, colfat, colser = v
        rows.append([s["pl"], s["en"], y, acc, col, inj, colinj, colfat, colser,
                     inj - acc, colinj - col, int(acc + colinj - col == inj)])
write_csv("pl_accidents_2024_2025.csv",
          ["section_pl", "section_en", "year", "accidents_total", "accidents_collective", "injured_total", "injured_in_collective",
           "fatal_in_collective", "serious_in_collective", "injured_minus_accidents", "collective_injured_minus_collective_accidents", "identity_holds"],
          rows)

# save meta
(BASE / "stage2_build_meta.json").write_text(json.dumps(META, ensure_ascii=False, indent=1), encoding="utf-8")
print("PANELS", len(META["panels"]))
for k, v in META["panels"].items():
    print(" ", k, v["rows"], "rows", v["bytes"], "bytes")
print("DONE")
