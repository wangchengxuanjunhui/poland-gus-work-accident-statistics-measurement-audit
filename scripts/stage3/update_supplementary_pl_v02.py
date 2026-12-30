# -*- coding: utf-8 -*-
"""Update Supplementary Tables S1-S7 for Manuscript_draft_v0.2_PL.md.

Changes: header version line; Table S2 note on the days-lost denominator (A1); new Table S7d
with section-level implied employment 2024-2025 and the agricultural anomaly (A2).
"""
import csv
import hashlib
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-波兰GUS工作事故统计测量审计"
S3 = BASE / "阶段3-B-波兰GUS工作事故统计测量审计"
SUPP = S3 / "Supplementary_Tables_S1_S7_PL.md"


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def clean(s):
    return s.replace("Δ", "").strip()


sec = read_csv("pl_sections_2024_2025.csv")
s24 = {clean(r["section_en"]): r for r in sec if r["year"] == "2024"}
s25 = {clean(r["section_en"]): r for r in sec if r["year"] == "2025"}
order = [clean(r["section_en"]) for r in sec if r["year"] == "2025"]

rows = []
for name in order:
    r24 = s24[name]
    r25 = s25[name]
    e24 = (Decimal(r24["injured"]) / Decimal(r24["rate_total_per_1000"]) * 1000).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    e25 = (Decimal(r25["injured"]) / Decimal(r25["rate_total_per_1000"]) * 1000).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    chg = ((e25 / e24 - 1) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    rows.append(f"| {name} | {r24['injured']} | {Decimal(r24['rate_total_per_1000']):.2f} | {e24:,.1f} | {r25['injured']} | {Decimal(r25['rate_total_per_1000']):.2f} | {e25:,.1f} | {chg:+.2f}% |")

table_s7d = "\n".join([
    "",
    "### Table S7d. Section-level implied employment, 2024 and 2025",
    "",
    "| NACE section | Injured 2024 | Rate 2024 | Implied employed 2024 | Injured 2025 | Rate 2025 | Implied employed 2025 | Change 2024–2025 |",
    "|---|---|---|---|---|---|---|---|",
    *rows,
    "",
    "Note: Implied employment = injured persons / published rate × 1,000, rounded to one decimal. Change is 2025 relative to 2024. Agriculture, forestry and fishing changed by −29.42% and the other 18 sections changed between −2.56% and +2.56%. Public documents do not show whether the agricultural change reflects a denominator definition change or a printed inconsistency; the values are an arithmetic reconstruction.",
    "",
])

t = SUPP.read_text(encoding="utf-8")
old_head = "> Supplementary material for: Manuscript_draft_v0.1_PL.md (Poland GUS work accident statistics measurement audit). Date: 31 December 2026."
new_head = "> Supplementary material for: Manuscript_draft_v0.2_PL.md (Poland GUS work accident statistics measurement audit). Date: 31 December 2026. Version 2 aligns with the Gate B v1 adjudicated revisions (A1, A2, B1, B5, B6, B8, B9)."
assert t.count(old_head) == 1
t = t.replace(old_head, new_head)

old_s2note = "Note: Rates are published values per 1,000 employed persons. Sections use NACE Rev. 2 categories A to S. Source dashes are shown as 0 and denote non-occurrence."
new_s2note = old_s2note + " Days lost per injured person is printed by GUS excluding persons injured in fatal accidents: 2,827,242 / 66,543 = 42.49 (2025) and 2,895,336 / 66,750 = 43.38 (2024); dividing by all injured persons gives 42.37 and 43.21."
assert t.count(old_s2note) == 1
t = t.replace(old_s2note, new_s2note)

if "### Table S7d." not in t:
    t = t.rstrip("\n") + "\n" + table_s7d

SUPP.write_text(t, encoding="utf-8")
print("supplementary bytes", SUPP.stat().st_size, "sha256", sha256(SUPP))
print("S7d rows", len(rows))
