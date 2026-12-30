# -*- coding: utf-8 -*-
"""Update the Supplementary Tables S1-S7 header for Manuscript_draft_v0.3_PL.md.

Only the header reference changes. No table content, value or note is modified.
"""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-波兰GUS工作事故统计测量审计"
SUPP = S3 / "Supplementary_Tables_S1_S7_PL.md"

t = SUPP.read_text(encoding="utf-8")
old = "> Supplementary material for: Manuscript_draft_v0.2_PL.md (Poland GUS work accident statistics measurement audit). Date: 31 December 2026. Version 2 aligns with the Gate B v1 adjudicated revisions (A1, A2, B1, B5, B6, B8, B9)."
new = "> Supplementary material for: Manuscript_draft_v0.3_PL.md (Poland GUS work accident statistics measurement audit). Date: 31 December 2026. Version 3 aligns with the Gate B v2 P2 clarifications (D1-D5, Q2, L2, L4). All tables, values and notes are unchanged from Version 2."
assert t.count(old) == 1
SUPP.write_text(t.replace(old, new), encoding="utf-8")
print("supplementary bytes", SUPP.stat().st_size, "sha256", hashlib.sha256(SUPP.read_bytes()).hexdigest())
