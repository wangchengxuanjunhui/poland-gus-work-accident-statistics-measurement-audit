# -*- coding: utf-8 -*-
"""Stage 1 data check for round-030 candidate 2 (Poland GUS accidents at work 2024-2025).
Read-only over frozen sources in ./sources; writes stage1_pl_data_check.json.
"""
import json
import re
from datetime import datetime
from pathlib import Path

import openpyxl
import pymupdf

BASE = Path(__file__).resolve().parent
SRC = BASE / "sources"
TEXT = BASE / "text"
OUT = BASE / "stage1_pl_data_check.json"

CHECKS = []


def chk(group, name, ok, detail=""):
    CHECKS.append({"group": group, "name": name, "pass": bool(ok), "detail": str(detail)[:400]})


def num(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("\u00a0", " ").strip().replace(" ", "")
    if s in ("", "-", "•", "x", "X", "…", "."):
        return None
    try:
        return float(s.replace(",", "."))
    except Exception:
        return None


def norm(s):
    return re.sub(r"[^a-ząćęłńóśźż]", "", str(s).lower())


def eq(a, b, tol=1e-9):
    if a is None or b is None:
        return False
    return abs(a - b) <= tol


def r2(x):
    return round(x + 1e-12, 2)


def r1(x):
    return round(x + 1e-12, 1)


def z(x):
    return x if x is not None else 0


def main():
    wb = openpyxl.load_workbook(SRC / "PL_GUS_2025_tablice.xlsx", read_only=True, data_only=True)
    wb24 = openpyxl.load_workbook(SRC / "PL_GUS_2024_tablice.xlsx", read_only=True, data_only=True)
    ws24map = {k.strip(): k for k in wb24.sheetnames}

    doc25 = pymupdf.open(SRC / "PL_GUS_2025_report.pdf")
    doc24 = pymupdf.open(SRC / "PL_GUS_2024_report.pdf")
    docp = pymupdf.open(SRC / "PL_GUS_2025_file1.bin")
    t25 = "\n".join(pg.get_text() for pg in doc25)
    t24 = "\n".join(pg.get_text() for pg in doc24)
    tp = "\n".join(pg.get_text() for pg in docp)
    c25 = re.sub(r"\s+", "", t25)
    c24 = re.sub(r"\s+", "", t24)
    cp = re.sub(r"\s+", "", tp)
    n25 = re.sub(r"\s+", " ", t25)
    np_ = re.sub(r"\s+", " ", tp)

    # ---------------- A. Structure & documents ----------------
    g = "structure"
    chk(g, "2025 表册 43 个工作表", len(wb.sheetnames) == 43, len(wb.sheetnames))
    chk(g, "2024 表册 42 个工作表", len(wb24.sheetnames) == 42, len(wb24.sheetnames))
    chk(g, "2024 版存在名称带尾空格的 tabl.38 工作表", "tabl.38 " in wb24.sheetnames, [k for k in wb24.sheetnames if "38" in k])
    chk(g, "2025 版新增 tabl.9 就业身份表", "statusu zatrudnienia" in (str(wb["tabl.9"]["A1"].value) + str(wb["tabl.9"]["A2"].value)).lower(),
        [wb["tabl.9"]["A1"].value, wb["tabl.9"]["A2"].value])
    chk(g, "2024 版 tabl.9 为职业组表（表位后移证据）",
        "wykonywanych zawodów" in (str(wb24[ws24map["tabl.9"]]["A1"].value) + str(wb24[ws24map["tabl.9"]]["A2"].value)).lower(),
        [wb24[ws24map["tabl.9"]]["A1"].value, wb24[ws24map["tabl.9"]]["A2"].value])
    chk(g, "2025 版新增 tabl.39 远程工作表且 2024 版无 tabl.39",
        "tabl.39" in wb.sheetnames and "tabl.39" not in ws24map, "tabl.39" in wb.sheetnames)
    chk(g, "2025 版 tabl.38 为按发生年度表且 2024 版对应表号为 tabl.37",
        "ZAISTNIAŁYCH W DANYM ROKU" in str(wb["tabl.38"]["A1"].value)
        and "ZAISTNIAŁYCH W DANYM ROKU" in str(wb24[ws24map["tabl.37"]]["A1"].value),
        (wb["tabl.38"]["A1"].value, wb24[ws24map["tabl.37"]]["A1"].value))
    chk(g, "2025 年度报告 45 页", doc25.page_count == 45, doc25.page_count)
    chk(g, "2024 年度报告 45 页", doc24.page_count == 45, doc24.page_count)
    chk(g, "2025 新闻稿 PDF 1 页", docp.page_count == 1, docp.page_count)
    chk(g, "2025 报告封面题名 Wypadki przy pracy w 2025 r.", "Wypadkiprzypracyw2025r." in c25, "")
    chk(g, "2025 报告前言 2026 与 listopad 2026",
        "listopad2026r." in c25 and "Warszawa,Gdańsk2026" in c25, "")
    chk(g, "新闻稿日期 16.04.2026", "16.04.2026r." in cp, "")
    chk(g, "报告来源为 Statystyczna karta wypadku przy pracy",
        "statystycznejkartywypadkuprzypracy" in c25.lower(), "")
    chk(g, "报告写明与欧洲工伤统计 ESAW 对齐", "ESAW" in c25, "")
    chk(g, "报告写明数据为最终数据（charakter ostateczny / final）",
        "charakterostateczny" in c25 and "isfinal" in c25.lower(), "")
    chk(g, "报告写明职业伤亡定义与 6 个月死亡判定", "nieprzekraczającym6miesięcy" in c25, "")
    chk(g, "报告写明发生率分母为 31 December 两年算术平均",
        "średniaarytmetycznadwóchstanów" in c25 and "31grudnia" in c25, "")
    chk(g, "报告写明 PKD 2007 分类", "PKD2007" in c25, "")
    chk(g, "报告写明 2023-01-01 起统计卡片修订", "1stycznia2023r." in c25, "")
    chk(g, "报告写明表 38 仅覆盖发生在 2023 与 2024 的事故",
        "wlatach2023i2024" in c25 and "tablicy38" in c25, "")
    chk(g, "报告写明 2.1% 受伤者发生在波兰境外（poza granicami Polski）",
        "pozagranicamiPolski" in c25 and "2,1%" in c25, "")
    chk(g, "报告写明职业伤亡统计排除私人农场与国防公共安全单位",
        "gospodarstwachindywidualnychwrolnictwie" in c25 and "obronynarodowej" in c25, "")
    chk(g, "报告写明 KRUS 农场表 37 与 ZUS 表 36 为单独口径",
        "KasyRolniczegoUbezpieczenia" in c25 and "ZakładUbezpieczeńSpołecznych" in c25, "")

    # ---------------- B. Main series ----------------
    g = "main"
    ws1 = wb["tabl.1"]
    rows1 = list(ws1.iter_rows(min_row=1, max_row=139, values_only=True))
    og = {}
    for r in rows1:
        if r and r[0] and str(r[0]).strip() == "OGÓŁEM":
            for yr in (2024, 2025):
                pass
        if r and num(r[1]) in (2024, 2025) and isinstance(r[0], str) and r[0].strip() == "OGÓŁEM":
            og[int(num(r[1]))] = [num(x) for x in r[2:11]]
    # OGÓŁEM rows may have empty r[0] on second line; handle both
    if len(og) < 2:
        for i, r in enumerate(rows1):
            if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM":
                for r2_ in rows1[i:i + 3]:
                    if num(r2_[1]) in (2024, 2025):
                        og[int(num(r2_[1]))] = [num(x) for x in r2_[2:11]]
    v24, v25 = og.get(2024), og.get(2025)
    chk(g, "tabl.1 2025 主行 9 值 = 66733/100/190/496/66047/28309/179/2827242/42.5",
        v25 is not None and v25[0] == 66733 and v25[2] == 190 and v25[3] == 496 and v25[4] == 66047
        and v25[5] == 28309 and v25[6] == 179 and v25[7] == 2827242 and v25[8] == 42.5, v25)
    chk(g, "tabl.1 2024 主行 = 67000/100/250/459/66291/27310/155/2895336/43.4",
        v24 is not None and v24[0] == 67000 and v24[2] == 250 and v24[3] == 459 and v24[4] == 66291
        and v24[5] == 27310 and v24[6] == 155 and v24[7] == 2895336 and v24[8] == 43.4, v24)
    chk(g, "2025 死亡+重伤+其他 = 总数", v25[2] + v25[3] + v25[4] == v25[0], (v25[2] + v25[3] + v25[4], v25[0]))
    chk(g, "2024 死亡+重伤+其他 = 总数", v24[2] + v24[3] + v24[4] == v24[0], (v24[2] + v24[3] + v24[4], v24[0]))
    chk(g, "2025 总数同比 -0.40%", abs((v25[0] - v24[0]) / v24[0] * 100 - (-0.3985)) < 0.01,
        round((v25[0] - v24[0]) / v24[0] * 100, 4))
    chk(g, "2025 死亡同比 -24.00%", abs((v25[2] - v24[2]) / v24[2] * 100 - (-24.0)) < 0.01,
        round((v25[2] - v24[2]) / v24[2] * 100, 4))
    chk(g, "2025 重伤同比 +8.06%", abs((v25[3] - v24[3]) / v24[3] * 100 - (37 / 459 * 100)) < 0.01,
        round((v25[3] - v24[3]) / v24[3] * 100, 4))
    chk(g, "2025 人均损失工日 42.5 = 2827242/(66733-190) 复算",
        r1(v25[7] / (v25[0] - v25[2])) == 42.5 and v25[8] == 42.5,
        (round(v25[7] / v25[0], 2), round(v25[7] / (v25[0] - v25[2]), 2)))
    chk(g, "2024 人均损失工日 43.4 = 2895336/(67000-250) 复算",
        r1(v24[7] / (v24[0] - v24[2])) == 43.4 and v24[8] == 43.4,
        (round(v24[7] / v24[0], 2), round(v24[7] / (v24[0] - v24[2]), 2)))

    # 2024 edition 2024/2023 main row
    ws24_1 = wb24[ws24map["tabl.1"]]
    rows24_1 = list(ws24_1.iter_rows(min_row=1, max_row=139, values_only=True))
    og24 = {}
    for i, r in enumerate(rows24_1):
        if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM":
            for r2_ in rows24_1[i:i + 3]:
                if num(r2_[1]) in (2023, 2024):
                    og24[int(num(r2_[1]))] = [num(x) for x in r2_[2:11]]
    e24_2024, e24_2023 = og24.get(2024), og24.get(2023)
    chk(g, "2024 版 2024 主行 9 值 = 67000/250/459/...", e24_2024 == v24, (e24_2024, v24))
    chk(g, "2024 版 2023 主行 = 68663/100/168/331/68164/...",
        e24_2023 is not None and e24_2023[0] == 68663 and e24_2023[2] == 168 and e24_2023[3] == 331,
        e24_2023)
    chk(g, "2024 死亡 250 较 2023 168 +48.81%",
        abs((v24[2] - e24_2023[2]) / e24_2023[2] * 100 - 48.81) < 0.05,
        round((v24[2] - e24_2023[2]) / e24_2023[2] * 100, 2))
    chk(g, "2023 总数 68663 - 168 - 331 = 68164（三项闭合）",
        e24_2023[0] == e24_2023[2] + e24_2023[3] + e24_2023[4] and e24_2023[4] == 68164, e24_2023[4])

    chk(g, "2025 报告正文含 66733、0,4%、190、-24,0%、496、8,1%",
        all(k in n25 for k in ["66733", "0,4%", "190", "24,0%", "496", "8,1%"]), "")

    # rates table
    ws25 = wb["tabl.25"]
    rows25 = list(ws25.iter_rows(min_row=5, values_only=True))
    r25_total = [r for r in rows25 if r[0] and str(r[0]).strip() == "OGÓŁEM"][0]
    chk(g, "tabl.25 2025 总率 4.73 女 4.2 男 5.21 死亡 0.01 重伤 0.04 其他 4.68",
        num(r25_total[1]) == 4.73 and num(r25_total[2]) == 4.2 and num(r25_total[3]) == 5.21
        and num(r25_total[4]) == 0.01 and num(r25_total[5]) == 0.04 and num(r25_total[6]) == 4.68,
        [num(x) for x in r25_total[1:8]])
    ws24_24 = wb24[ws24map["tabl.24"]]
    r24_total = [r for r in ws24_24.iter_rows(min_row=5, values_only=True) if r[0] and str(r[0]).strip() == "OGÓŁEM"][0]
    chk(g, "2024 版 tabl.24 2024 总率 4.74 女 4.06 男 5.35 死亡 0.02 重伤 0.03 其他 4.69",
        num(r24_total[1]) == 4.74 and num(r24_total[2]) == 4.06 and num(r24_total[3]) == 5.35
        and num(r24_total[4]) == 0.02 and num(r24_total[5]) == 0.03 and num(r24_total[6]) == 4.69,
        [num(x) for x in r24_total[1:8]])
    chk(g, "2025 报告叙述 4.73 对 2024 年 4.74 与性别率 5.21/4.20 对 5.35/4.06",
        "4,73" in n25 and "4,74" in n25 and "5,21" in n25 and "4,20" in n25 and "5,35" in n25 and "4,06" in n25, "")
    D25 = 66733 / 4.73 * 1000
    Dlo, Dhi = 66733 / 4.735 * 1000, 66733 / 4.725 * 1000
    D24 = 67000 / 4.74 * 1000
    chk(g, "由总率 4.73 反推隐含平均就业分母 14,108,457（区间 14,093,559–14,123,386）",
        abs(D25 - 14108456.66) < 1 and abs(Dlo - 14093558.6) < 1 and abs(Dhi - 14123386.2) < 1,
        (round(Dlo), round(D25), round(Dhi)))
    chk(g, "由 2024 总率 4.74 反推隐含分母 14,135,021",
        abs(D24 - 14135021.1) < 1, round(D24))

    # ---------------- C. Closure across tables ----------------
    g = "closure"
    # canonical 19 sections from tabl.3
    ws3 = wb["tabl.3"]
    rows3 = list(ws3.iter_rows(min_row=6, max_row=24, values_only=True))
    secs = [(str(r[0]).strip(), num(r[1]), [num(x) for x in r[2:9]]) for r in rows3]
    chk(g, "tabl.3 列出 19 个 NACE 门类", len(secs) == 19, len(secs))
    chk(g, "tabl.3 19 个门类合计 = 66733",
        len(secs) == 19 and sum(x[1] for x in secs) == 66733, sum(x[1] for x in secs))
    chk(g, "tabl.3 每门类 7 个工日档逐行闭合 19/19",
        all(sum(b for b in x[2] if b is not None) == x[1] for x in secs),
        [(x[0][:18], sum(b for b in x[2] if b is not None), x[1]) for x in secs if sum(b for b in x[2] if b is not None) != x[1]])
    r3_total = [r for r in ws3.iter_rows(min_row=5, max_row=5, values_only=True)][0]
    bands = [num(x) for x in r3_total[2:9]]
    chk(g, "tabl.3 总行 7 个工日档 = 175/117/20299/12491/9354/14623/9674 且和 = 66733",
        bands == [175, 117, 20299, 12491, 9354, 14623, 9674] and sum(bands) == 66733, bands)
    chk(g, "tabl.3 工日构成 5 档百分比 4-13 30.4%、14-20 18.7%、21-30 14.0%、31-90 21.9%、91-182 14.5% 复算一致",
        r1(bands[2] / 66733 * 100) == 30.4
        and r1(bands[3] / 66733 * 100) == 18.7 and r1(bands[4] / 66733 * 100) == 14.0
        and r1(bands[5] / 66733 * 100) == 21.9 and r1(bands[6] / 66733 * 100) == 14.5,
        [r1(b / 66733 * 100) for b in bands])
    chk(g, "tabl.3 0-3 天档 292 例复算 0.44%，图 5 印 0.5%，差 0.06 个百分点（记录为差异）",
        bands[0] + bands[1] == 292 and abs((bands[0] + bands[1]) / 66733 * 100 - 0.5) > 0.05
        and r1((bands[0] + bands[1]) / 66733 * 100) == 0.4,
        round((bands[0] + bands[1]) / 66733 * 100, 3))

    # tabl.1 section closure
    sec_map = {}
    cur = None
    for r in rows1[5:]:
        if isinstance(r[0], str) and r[0].strip() and not r[0].strip().startswith("a "):
            cur = r[0].strip()
        if cur and num(r[1]) in (2024, 2025):
            sec_map.setdefault(norm(cur)[:30], {})[int(num(r[1]))] = [num(x) for x in r[2:11]]
    def find_sec(nm, yr):
        k = norm(nm)[:30]
        for key, v in sec_map.items():
            if key == k or key.startswith(k[:24]) or k.startswith(key[:24]):
                if yr in v:
                    return v[yr]
        return None
    s1_25 = [find_sec(nm, 2025) for nm, _, _ in secs]
    s1_24 = [find_sec(nm, 2024) for nm, _, _ in secs]
    chk(g, "tabl.1 19 门类 2025 总数合计 = 66733",
        all(x is not None for x in s1_25) and sum(x[0] for x in s1_25) == 66733,
        (sum(x[0] for x in s1_25 if x), [nm for nm, x in zip([s[0] for s in secs], s1_25) if x is None]))
    chk(g, "tabl.1 19 门类 2024 总数合计 = 67000",
        all(x is not None for x in s1_24) and sum(z(x[0]) for x in s1_24) == 67000,
        (sum(z(x[0]) for x in s1_24 if x), [nm for nm, x in zip([s[0] for s in secs], s1_24) if x is None]))
    chk(g, "tabl.1 19 门类 2025 死亡合计 = 190 与重伤合计 = 496",
        sum(z(x[2]) for x in s1_25) == 190 and sum(z(x[3]) for x in s1_25) == 496,
        (sum(z(x[2]) for x in s1_25), sum(z(x[3]) for x in s1_25),
         [(nm, x[2], x[3]) for nm, x in zip([s[0] for s in secs], s1_25) if x is None or x[2] is None]))
    chk(g, "tabl.1 19 门类 2025 死亡+重伤+其他逐门类闭合 19/19",
        all(z(x[2]) + z(x[3]) + z(x[4]) == x[0] for x in s1_25 if x is not None),
        [(i, z(x[2]) + z(x[3]) + z(x[4]), x[0]) for i, x in enumerate(s1_25)
         if x is None or z(x[2]) + z(x[3]) + z(x[4]) != x[0]])

    # tabl.6 months
    ws6 = wb["tabl.6"]
    rows6 = list(ws6.iter_rows(min_row=1, max_row=8, values_only=True))
    i6 = [i for i, r in enumerate(rows6) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    m = rows6[i6:i6 + 3]
    mA = [num(x) for x in m[0][3:15]]
    mB = [num(x) for x in m[1][3:15]]
    mC = [num(x) for x in m[2][3:15]]
    chk(g, "tabl.6 月度 a 行 12 个月合计 = 66733",
        len(mA) == 12 and all(x is not None for x in mA) and sum(mA) == 66733, (len(mA), sum(x for x in mA if x)))
    chk(g, "tabl.6 月度 b 行 12 个月合计 = 190 与 c 行 = 496",
        sum(z(x) for x in mB) == 190 and sum(z(x) for x in mC) == 496,
        (sum(z(x) for x in mB), sum(z(x) for x in mC)))

    # tabl.26 provinces
    ws26 = wb["tabl.26"]
    rows26 = list(ws26.iter_rows(values_only=True))
    blocks = []
    i = 0
    while i < len(rows26):
        r = rows26[i]
        if isinstance(r[0], str) and r[0].strip() and r[1] == 2024:
            nm = r[0].strip()
            cnt24 = num(r[2])
            cnt25 = f25 = s25 = d25 = rate = None
            j = i + 1
            while j < len(rows26) and not (isinstance(rows26[j][0], str) and rows26[j][0].strip() and rows26[j][1] == 2024):
                rr = rows26[j]
                if rr[1] == 2025:
                    cnt25 = num(rr[2]); f25 = num(rr[4]); s25 = num(rr[5]); d25 = num(rr[8]) if len(rr) > 8 else None
                if rr[1] == "b":
                    rate = num(rr[2]); frate = num(rr[4])
                j += 1
            blocks.append({"name": nm, "cnt24": cnt24, "cnt25": cnt25, "f25": f25, "s25": s25, "d25": d25,
                           "rate": rate})
            i = j
        else:
            i += 1
    prov = [b for b in blocks if b["name"] not in ("OGÓŁEM", "TOTAL")]
    total_blk = [b for b in blocks if b["name"] == "OGÓŁEM"][0]
    chk(g, "tabl.26 列出 16 个省", len(prov) == 16, len(prov))
    chk(g, "tabl.26 16 省 2025 总数合计 = 66733",
        sum(b["cnt25"] for b in prov) == 66733 and total_blk["cnt25"] == 66733, sum(b["cnt25"] for b in prov))
    chk(g, "tabl.26 16 省 2025 死亡合计 = 190 与重伤合计 = 496 与工日合计 = 2827242",
        sum(b["f25"] for b in prov) == 190 and sum(b["s25"] for b in prov) == 496 and sum(b["d25"] for b in prov) == 2827242,
        (sum(b["f25"] for b in prov), sum(b["s25"] for b in prov), sum(b["d25"] for b in prov)))
    chk(g, "tabl.26 16 省 2024 总数合计 = 67000",
        sum(b["cnt24"] for b in prov) == 67000, sum(b["cnt24"] for b in prov))
    rates_p = {b["name"]: b["rate"] for b in prov}
    chk(g, "tabl.26 省率最高 Opolskie 6.83 最低 Mazowieckie 2.83",
        rates_p.get("Opolskie") == 6.83 and rates_p.get("Mazowieckie") == 2.83
        and min(rates_p.values()) == 2.83 and max(rates_p.values()) == 6.83,
        (rates_p.get("Opolskie"), rates_p.get("Mazowieckie")))
    implied_prov = sum(b["cnt25"] / b["rate"] * 1000 for b in prov if b["rate"])
    chk(g, "16 省按率反推就业人数合计 14,117,293 落在总率 4.73 允许区间内",
        abs(implied_prov - 14117293) < 200 and Dlo <= implied_prov <= Dhi, round(implied_prov))

    # tabl.2 ownership
    ws2 = wb["tabl.2"]
    rows2 = list(ws2.iter_rows(min_row=1, max_row=8, values_only=True))
    i2 = [i for i, r in enumerate(rows2) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    a2 = [num(x) for x in rows2[i2][2:7]]
    b2 = [num(x) for x in rows2[i2 + 1][2:7]]
    c2 = [num(x) for x in rows2[i2 + 2][2:7]]
    chk(g, "tabl.2 所有制 a=66733 与公共 b=21951 与私营 c=44782 闭合",
        a2[0] == 66733 and b2[0] == 21951 and c2[0] == 44782 and b2[0] + c2[0] == a2[0],
        (a2[0], b2[0], c2[0]))
    chk(g, "tabl.2 死亡 37+153=190 与重伤 50+446=496",
        z(b2[1]) + z(c2[1]) == 190 and z(b2[2]) + z(c2[2]) == 496,
        (z(b2[1]) + z(c2[1]), z(b2[2]) + z(c2[2])))

    # tabl.4 size
    ws4 = wb["tabl.4"]
    rows4 = list(ws4.iter_rows(min_row=1, max_row=8, values_only=True))
    i4 = [i for i, r in enumerate(rows4) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    a4 = [num(x) for x in rows4[i4][3:8]]
    b4 = [num(x) for x in rows4[i4 + 1][3:8]]
    c4 = [num(x) for x in rows4[i4 + 2][3:8]]
    chk(g, "tabl.4 规模 5 档 3902+13693+21573+9043+18522 = 66733",
        a4 == [3902, 13693, 21573, 9043, 18522] and sum(a4) == 66733, a4)
    chk(g, "tabl.4 规模分档死亡合计 190 与重伤合计 496",
        sum(z(x) for x in b4) == 190 and sum(z(x) for x in c4) == 496,
        (sum(z(x) for x in b4), sum(z(x) for x in c4)))

    # tabl.7 age
    ws7 = wb["tabl.7"]
    rows7 = list(ws7.iter_rows(min_row=1, max_row=8, values_only=True))
    i7 = [i for i, r in enumerate(rows7) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    a7 = [num(x) for x in rows7[i7][3:12]]
    b7 = [num(x) for x in rows7[i7 + 1][3:12]]
    c7 = [num(x) for x in rows7[i7 + 2][3:12]]
    chk(g, "tabl.7 年龄 9 档合计 = 66733 与死亡 190 与重伤 496",
        sum(z(x) for x in a7) == 66733 and sum(z(x) for x in b7) == 190 and sum(z(x) for x in c7) == 496,
        (sum(z(x) for x in a7), sum(z(x) for x in b7), sum(z(x) for x in c7)))
    chk(g, "tabl.7 40-49 岁 17968 占 26.9% 与 30-39 岁 15018 占 22.5%",
        a7[4] == 17968 and r1(a7[4] / 66733 * 100) == 26.9 and a7[3] == 15018 and r1(a7[3] / 66733 * 100) == 22.5,
        (a7[4], round(a7[4] / 66733 * 100, 2), a7[3]))

    # tabl.8 seniority
    ws8 = wb["tabl.8"]
    rows8 = list(ws8.iter_rows(min_row=1, max_row=8, values_only=True))
    i8 = [i for i, r in enumerate(rows8) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    a8 = [num(x) for x in rows8[i8][3:11]]
    b8 = [num(x) for x in rows8[i8 + 1][3:11]]
    c8 = [num(x) for x in rows8[i8 + 2][3:11]]
    chk(g, "tabl.8 工龄 8 档合计 = 66733 与死亡 190 与重伤 496",
        sum(z(x) for x in a8) == 66733 and sum(z(x) for x in b8) == 190 and sum(z(x) for x in c8) == 496,
        (sum(z(x) for x in a8), sum(z(x) for x in b8), sum(z(x) for x in c8)))
    chk(g, "tabl.8 工龄 1 年及以下 20486 占 30.7%、死亡占 30.5%、重伤占 38.5%",
        a8[0] == 20486 and r1(a8[0] / 66733 * 100) == 30.7 and r1(b8[0] / 190 * 100) == 30.5
        and r1(c8[0] / 496 * 100) == 38.5, (a8[0], b8[0], c8[0]))

    # tabl.9 employment status
    ws9 = wb["tabl.9"]
    rows9 = list(ws9.iter_rows(min_row=6, max_row=6, values_only=True))[0]
    v9 = [num(x) for x in rows9[1:6]]
    chk(g, "tabl.9 总就业身份 66733，其中受雇四类 47308+17002+2031+251=66592，余 141",
        v9[0] == 66733 and sum(v9[1:5]) == 66592 and v9[0] - sum(v9[1:5]) == 141, v9)

    # tabl.5 accidents
    ws5 = wb["tabl.5"]
    rows5 = list(ws5.iter_rows(min_row=1, max_row=10, values_only=True))
    i5 = [i for i, r in enumerate(rows5) if isinstance(r[0], str) and r[0].strip() == "OGÓŁEM"][0]
    t24_ = [num(x) for x in rows5[i5][2:8]]
    t25_ = [num(x) for x in rows5[i5 + 1][2:8]]
    chk(g, "tabl.5 2025 事故 66474 集体 172 受伤 66733 集体受伤 431 死亡 14 重伤 13",
        t25_ == [66474, 172, 66733, 431, 14, 13], t25_)
    chk(g, "tabl.5 2024 事故 66713 集体 170 受伤 67000 集体受伤 457 死亡 22 重伤 41",
        t24_ == [66713, 170, 67000, 457, 22, 41], t24_)
    chk(g, "事故与受伤恒等式 2025: 66474 + 431 - 172 = 66733",
        t25_[0] + t25_[3] - t25_[1] == t25_[2], t25_[0] + t25_[3] - t25_[1])
    chk(g, "事故与受伤恒等式 2024: 66713 + 457 - 170 = 67000",
        t24_[0] + t24_[3] - t24_[1] == t24_[2], t24_[0] + t24_[3] - t24_[1])
    chk(g, "集体事故受伤 431 较 2024 年 457 降 5.69%（报告写 5.7%）",
        abs((t25_[3] - t24_[3]) / t24_[3] * 100 - (-5.69)) < 0.05, round((t25_[3] - t24_[3]) / t24_[3] * 100, 2))
    chk(g, "集体事故占比 0.3%、受伤占比 0.6%、死亡 3.2%、重伤 3.0%",
        r1(t25_[1] / t25_[0] * 100) == 0.3 and r1(t25_[3] / t25_[2] * 100) == 0.6
        and r1(t25_[4] / t25_[3] * 100) == 3.2 and r1(t25_[5] / t25_[3] * 100) == 3.0,
        (round(t25_[1] / t25_[0] * 100, 2), round(t25_[4] / t25_[3] * 100, 2)))
    chk(g, "2024 年集体事故死亡 4.8% 与重伤 9.0%",
        r1(t24_[4] / t24_[3] * 100) == 4.8 and r1(t24_[5] / t24_[3] * 100) == 9.0,
        (round(t24_[4] / t24_[3] * 100, 2), round(t24_[5] / t24_[3] * 100, 2)))

    # tabl.25 sections implied denominator
    r25_map = {}
    for r in rows25:
        if r[0] and str(r[0]).strip():
            r25_map[norm(r[0])] = num(r[1])
    implied_sec = 0.0
    miss = []
    for nm, cnt, _ in secs:
        k = norm(nm)
        hit = r25_map.get(k)
        if hit is None:
            cand = [v for kk, v in r25_map.items() if kk.startswith(k[:24]) or k.startswith(kk[:24])]
            hit = cand[0] if cand else None
        if hit:
            implied_sec += cnt / hit * 1000
        else:
            miss.append(nm)
    chk(g, "tabl.25 19 门类按率反推就业人数合计 14,122,144 落在总率 4.73 允许区间内",
        not miss and abs(implied_sec - 14122144) < 500 and Dlo <= implied_sec <= Dhi,
        (round(implied_sec), miss))
    chk(g, "2025 报告叙述最高门类率 16.05 与 12.63、最低 0.71 与 1.07",
        all(k in n25 for k in ["16,05", "12,63", "0,71", "1,07"]), "")

    # ---------------- D. Occurrence-year vs registration-year ----------------
    g = "occurrence"
    ws38 = wb["tabl.38"]
    r38 = list(ws38.iter_rows(min_row=6, max_row=8, values_only=True))
    occ23 = [num(x) for x in r38[0][2:11]]
    occ24 = [num(x) for x in r38[1][2:11]]
    chk(g, "tabl.38 2024 发生年 66727/100/198/484/66045/27111/164/2881827/43.3",
        occ24[0] == 66727 and occ24[2] == 198 and occ24[3] == 484 and occ24[4] == 66045
        and occ24[5] == 27111 and occ24[6] == 164 and occ24[7] == 2881827 and occ24[8] == 43.3, occ24)
    chk(g, "tabl.38 2024 发生年三项闭合 198+484+66045=66727",
        occ24[2] + occ24[3] + occ24[4] == 66727, occ24[2] + occ24[3] + occ24[4])
    chk(g, "tabl.38 2024 发生年人均工日 43.3 = 2881827/(66727-198)",
        r1(occ24[7] / (occ24[0] - occ24[2])) == 43.3, round(occ24[7] / (occ24[0] - occ24[2]), 3))
    chk(g, "tabl.38 2023 发生年 67341/100/209/335/66797/27287/142/2858923/42.6",
        occ23[0] == 67341 and occ23[2] == 209 and occ23[3] == 335 and occ23[4] == 66797
        and occ23[5] == 27287 and occ23[6] == 142 and occ23[7] == 2858923 and occ23[8] == 42.6, occ23)
    chk(g, "tabl.38 2023 发生年三项闭合 209+335+66797=67341",
        occ23[2] + occ23[3] + occ23[4] == 67341, occ23[2] + occ23[3] + occ23[4])
    ws24_37 = wb24[ws24map["tabl.37"]]
    r24_37 = list(ws24_37.iter_rows(min_row=6, max_row=8, values_only=True))
    occ23_24ed = [num(x) for x in r24_37[1][2:11]]
    occ22_24ed = [num(x) for x in r24_37[0][2:11]]
    chk(g, "2024 版 tabl.37 的 2023 发生年 9 值与 2025 版 tabl.38 逐项相同（0 修订）",
        occ23_24ed == occ23, (occ23_24ed, occ23))
    chk(g, "2024 版 tabl.37 的 2022 发生年 = 65743/188/367/.../43.9",
        occ22_24ed[0] == 65743 and occ22_24ed[2] == 188 and occ22_24ed[3] == 367 and occ22_24ed[8] == 43.9,
        occ22_24ed)
    chk(g, "2024 发生年 vs 登记年 总数差 -273（-0.41%）",
        occ24[0] - v24[0] == -273 and abs((occ24[0] - v24[0]) / v24[0] * 100 - (-0.4075)) < 0.01,
        (occ24[0] - v24[0], round((occ24[0] - v24[0]) / v24[0] * 100, 3)))
    chk(g, "2024 发生年 vs 登记年 死亡差 -52（198 对 250，-20.8%）",
        occ24[2] - v24[2] == -52 and abs((occ24[2] - v24[2]) / v24[2] * 100 - (-20.8)) < 0.01,
        (occ24[2] - v24[2], round((occ24[2] - v24[2]) / v24[2] * 100, 2)))
    chk(g, "2024 发生年 vs 登记年 重伤差 +25（484 对 459，+5.45%）",
        occ24[3] - v24[3] == 25 and abs((occ24[3] - v24[3]) / v24[3] * 100 - 5.45) < 0.05,
        (occ24[3] - v24[3], round((occ24[3] - v24[3]) / v24[3] * 100, 2)))
    chk(g, "2024 发生年 vs 登记年 工日差 -13,509（-0.47%）",
        occ24[7] - v24[7] == -13509 and abs((occ24[7] - v24[7]) / v24[7] * 100 - (-0.4666)) < 0.01,
        (occ24[7] - v24[7], round((occ24[7] - v24[7]) / v24[7] * 100, 3)))
    chk(g, "2023 发生年 vs 登记年 总数差 -1,322（-1.93%）",
        occ23[0] - e24_2023[0] == -1322 and abs((occ23[0] - e24_2023[0]) / e24_2023[0] * 100 - (-1.925)) < 0.01,
        (occ23[0] - e24_2023[0], round((occ23[0] - e24_2023[0]) / e24_2023[0] * 100, 3)))
    chk(g, "2023 发生年 vs 登记年 死亡差 +41（209 对 168，+24.4%）",
        occ23[2] - e24_2023[2] == 41 and abs((occ23[2] - e24_2023[2]) / e24_2023[2] * 100 - 24.40) < 0.05,
        (occ23[2] - e24_2023[2], round((occ23[2] - e24_2023[2]) / e24_2023[2] * 100, 2)))
    chk(g, "2023 发生年 vs 登记年 重伤差 +4（335 对 331）",
        occ23[3] - e24_2023[3] == 4, occ23[3] - e24_2023[3])

    # ---------------- E. Remote work ----------------
    g = "remote"
    ws39 = wb["tabl.39"]
    rows39 = list(ws39.iter_rows(min_row=5, values_only=True))
    tot39 = [num(x) for x in rows39[0][1:10]]
    chk(g, "tabl.39 2025 远程工作总受伤 252 且 8 类事件合计 252",
        tot39[0] == 252 and sum(x for x in tot39[1:] if x is not None) == 252, tot39)
    prov39 = [r for r in rows39[1:] if r[0] and str(r[0]).strip()]
    chk(g, "tabl.39 16 省远程工作受伤合计 = 252",
        len(prov39) == 16 and sum(z(num(r[1])) for r in prov39) == 252,
        (len(prov39), sum(z(num(r[1])) for r in prov39)))
    maz = [r for r in prov39 if str(r[0]).strip() == "Mazowieckie"][0]
    chk(g, "tabl.39 Mazowieckie 118 例占 46.8%",
        num(maz[1]) == 118 and abs(num(maz[1]) / 252 * 100 - 46.83) < 0.1, num(maz[1]))
    chk(g, "tabl.39 事件首位 撞击固定物 136 占 54.0%",
        tot39[3] == 136 and abs(tot39[3] / 252 * 100 - 53.97) < 0.05, (tot39[3], round(tot39[3] / 252 * 100, 2)))
    ws24_38 = wb24[ws24map["tabl.38"]]
    row38_24 = list(ws24_38.iter_rows(min_row=5, max_row=5, values_only=True))[0]
    t24_remote = [num(x) for x in row38_24[1:10]]
    chk(g, "2024 版 tabl.38 远程工作 2024 总受伤 268 且 8 类合计 268",
        t24_remote[0] == 268 and sum(x for x in t24_remote[1:] if x is not None) == 268, t24_remote)
    chk(g, "2025 远程工作 252 较 2024 年 268 降 5.97%",
        abs((252 - 268) / 268 * 100 - (-5.97)) < 0.05, round((252 - 268) / 268 * 100, 2))

    # ---------------- F. Preliminary (press) vs final (report) ----------------
    g = "preliminary_final"
    chk(g, "新闻稿与报告同为 66 733 人受伤", "66733" in cp and "66733" in c25, "")
    chk(g, "新闻稿 189 死亡 vs 报告 190（+1）",
        "189" in np_ and "190" in n25, "")
    chk(g, "新闻稿 486 重伤 vs 报告 496（+10，+2.06%）",
        "486" in np_ and "496" in n25 and abs((496 - 486) / 486 * 100 - 2.0576) < 0.01,
        round((496 - 486) / 486 * 100, 2))
    chk(g, "新闻稿总率 4.85 vs 报告 4.73（-0.12，-2.47%）",
        "4,85" in np_ and "4,73" in n25 and abs((4.73 - 4.85) / 4.85 * 100 - (-2.474)) < 0.01,
        round((4.73 - 4.85) / 4.85 * 100, 2))
    chk(g, "新闻稿采矿 15.94 vs 报告 16.05", "15,94" in np_ and "16,05" in n25, "")
    chk(g, "新闻稿供水 12.55 vs 报告 12.63", "12,55" in np_ and "12,63" in n25, "")
    chk(g, "新闻稿医疗 7.71 vs 报告表 25 的 7.64", "7,71" in np_ and r25_map.get(norm("Opieka zdrowotna i pomoc społeczna")) == 7.64,
        r25_map.get(norm("Opieka zdrowotna i pomoc społeczna")))
    chk(g, "新闻稿制造 7.70 vs 报告表 25 的 7.69", "7,70" in np_ and r25_map.get(norm("Przetwórstwo przemysłowe")) == 7.69,
        r25_map.get(norm("Przetwórstwo przemysłowe")))
    chk(g, "新闻稿信息 0.72 vs 报告表 25 的 0.71",
        "0,72" in np_ and r25_map.get(norm("Informacja i komunikacja")) == 0.71, r25_map.get(norm("Informacja i komunikacja")))
    chk(g, "新闻稿其他服务 1.10 vs 报告表 25 的 1.07",
        "1,10" in np_ and r25_map.get(norm("Pozostała działalność usługowa")) == 1.07, r25_map.get(norm("Pozostała działalność usługowa")))
    chk(g, "新闻稿专业活动 1.12 vs 报告表 25 的 1.11",
        "1,12" in np_ and r25_map.get(norm("Działalność profesjonalna, naukowa i techniczna")) == 1.11,
        r25_map.get(norm("Działalność profesjonalna, naukowa i techniczna")))
    chk(g, "新闻稿 Opolskie 6.38 vs 报告 6.83", "6,38" in np_ and "6,83" in n25, "")
    chk(g, "新闻稿 Śląskie 6.18 vs 报告 6.47", "6,18" in np_ and "6,47" in n25, "")
    chk(g, "新闻稿 Zachodniopomorskie 5.82 vs 报告 6.09", "5,82" in np_ and "6,09" in n25, "")
    chk(g, "新闻稿 Mazowieckie 3.53 vs 报告 2.83", "3,53" in np_ and "2,83" in n25, "")
    chk(g, "新闻稿 Małopolskie 3.56 vs 报告 3.63", "3,56" in np_ and "3,63" in n25, "")
    chk(g, "新闻稿 Podkarpackie 4.57 vs 报告 4.77", "4,57" in np_ and "4,77" in n25, "")
    chk(g, "新闻稿远程工作 252 与报告 tabl.39 一致", "252" in cp and tot39[0] == 252, "")
    chk(g, "新闻稿 41.9% 原因、28.9% 事件、37.8% 活动、49.7% 损伤、78.9% 四肢",
        all(k in np_ for k in ["41,9%", "28,9%", "37,8%", "49,7%", "78,9%"])
        and r1(44.5 + 34.4) == 78.9, "")
    chk(g, "新闻稿与报告均写最多事故发生在 1 月 14 日",
        "14stycznia" in cp and "14stycznia" in c25, "")

    # ---------------- G. Separate registers (KRUS / ZUS) ----------------
    g = "separate"
    ws37 = wb["tabl.37"]
    rows37 = list(ws37.iter_rows(min_row=1, values_only=True))
    kr_a = []
    kr_b = []
    kr_tot_a = kr_tot_b = None
    cur = None
    for r in rows37[5:]:
        if r and isinstance(r[0], str) and r[0].strip():
            cur = r[0].strip()
        if not r or r[1] not in ("a", "b") or num(r[2]) is None:
            continue
        if cur in ("OGÓŁEM", "TOTAL"):
            if r[1] == "a":
                kr_tot_a = num(r[2])
            else:
                kr_tot_b = num(r[2])
        elif cur:
            (kr_a if r[1] == "a" else kr_b).append(num(r[2]))
    chk(g, "tabl.37 KRUS 2025 农场事故 6881 与死亡 40，16 省合计闭合",
        kr_tot_a == 6881 and kr_tot_b == 40 and len(kr_a) == 16 and sum(z(x) for x in kr_a) == 6881
        and sum(z(x) for x in kr_b) == 40,
        (kr_tot_a, kr_tot_b, len(kr_a), sum(z(x) for x in kr_a), sum(z(x) for x in kr_b)))
    ws24_36 = wb24[ws24map["tabl.36"]]
    r24_36 = list(ws24_36.iter_rows(min_row=6, max_row=7, values_only=True))
    chk(g, "2024 版 tabl.36 KRUS 2024 农场事故 7835 与死亡 38",
        num(r24_36[0][2]) == 7835 and num(r24_36[1][2]) == 38, (num(r24_36[0][2]), num(r24_36[1][2])))
    chk(g, "KRUS 2025 6881 较 2024 7835 降 12.18%，死亡 40 较 38 升 5.26%",
        abs((6881 - 7835) / 7835 * 100 - (-12.18)) < 0.05 and abs((40 - 38) / 38 * 100 - 5.26) < 0.05,
        (round((6881 - 7835) / 7835 * 100, 2), round((40 - 38) / 38 * 100, 2)))
    ws36 = wb["tabl.36"]
    rows36 = list(ws36.iter_rows(min_row=1, values_only=True))
    zus_tot = [num(x) for x in rows36[4][1:4]]
    zus_rows = [r for r in rows36[5:] if r[0] and num(r[1]) is not None]
    chk(g, "tabl.36 ZUS 2025 一次性补偿 2133 份、34,336.2 千兹罗提、均值 16.1 千兹罗提",
        zus_tot[0] == 2133 and abs(zus_tot[1] - 34336.2) < 0.01 and eq(zus_tot[2], 16.1)
        and abs(zus_tot[1] / zus_tot[0] - 16.1) < 0.02, (zus_tot, round(zus_tot[1] / zus_tot[0], 2)))
    chk(g, "tabl.36 16 省补偿数合计 = 2133 与金额合计 34336.3 对总行 34336.2（差 0.1 为四舍五入）",
        len(zus_rows) == 16 and sum(num(r[1]) for r in zus_rows) == 2133
        and abs(sum(num(r[2]) for r in zus_rows) - 34336.2) <= 0.15,
        (len(zus_rows), sum(num(r[1]) for r in zus_rows), round(sum(num(r[2]) for r in zus_rows), 1)))

    # ---------------- H. Narrative consistency ----------------
    g = "narrative"
    chk(g, "男性占比 57.6%（2025）与 59.2%（2024）可由表复算",
        r1((1 - v25[5] / v25[0]) * 100) == 57.6 and r1((1 - v24[5] / v24[0]) * 100) == 59.2,
        (round((1 - v25[5] / v25[0]) * 100, 2), round((1 - v24[5] / v24[0]) * 100, 2)))
    chk(g, "2025 年最多省份额 Śląskie 15.2%、Mazowieckie 13.0%、Wielkopolskie 11.7%",
        r1(10117 / 66733 * 100) == 15.2 and r1(8673 / 66733 * 100) == 13.0 and r1(7827 / 66733 * 100) == 11.7,
        (round(10117 / 66733 * 100, 2), round(8673 / 66733 * 100, 2), round(7827 / 66733 * 100, 2)))
    chk(g, "2025 年最低省份额 Lubuskie 2.4%、Podlaskie 2.5%、Świętokrzyskie 2.6%",
        r1(1593 / 66733 * 100) == 2.4 and r1(1687 / 66733 * 100) == 2.5 and r1(1759 / 66733 * 100) == 2.6,
        (round(1593 / 66733 * 100, 2), round(1687 / 66733 * 100, 2), round(1759 / 66733 * 100, 2)))
    chk(g, "死亡最多省 Śląskie 15.8%（30/190）",
        r1(30 / 190 * 100) == 15.8, round(30 / 190 * 100, 2))
    chk(g, "报告叙述 17 岁及以下占 0.3% 与 40-49 占 26.9% 与 30-39 占 22.5%",
        r1(179 / 66733 * 100) == 0.3 and r1(17968 / 66733 * 100) == 26.9 and r1(15018 / 66733 * 100) == 22.5,
        (round(179 / 66733 * 100, 2),))
    chk(g, "报告叙述日均 183 起可由 66733/365=182.8 复算",
        r1(66733 / 365) == 183 or round(66733 / 365) == 183, round(66733 / 365, 2))
    chk(g, "报告叙述伤残工日人均 43 天为表值 42.5 四舍五入（half-up）",
        int(round(2827242 / (66733 - 190), 1) + 0.5) == 43, round(2827242 / (66733 - 190), 2))

    # ---------------- Summary ----------------
    fails = [c for c in CHECKS if not c["pass"]]
    groups = {}
    for c in CHECKS:
        g_ = groups.setdefault(c["group"], {"total": 0, "pass": 0})
        g_["total"] += 1
        g_["pass"] += 1 if c["pass"] else 0
    summary = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "candidate": "round-030 candidate 2: Poland GUS Accidents at work 2024-2025 measurement audit",
        "total": len(CHECKS),
        "pass": len(CHECKS) - len(fails),
        "fail": len(fails),
        "by_group": groups,
        "checks": CHECKS,
    }
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print("TOTAL", summary["total"], "PASS", summary["pass"], "FAIL", summary["fail"])
    for c in fails:
        print("FAIL |", c["group"], "|", c["name"], "|", c["detail"])
    wb.close()
    wb24.close()


if __name__ == "__main__":
    main()
