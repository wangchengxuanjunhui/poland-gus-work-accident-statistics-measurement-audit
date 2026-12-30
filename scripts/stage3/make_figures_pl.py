# -*- coding: utf-8 -*-
"""Build Figure 1 and Figure 2 for the Poland GUS work accident statistics measurement audit.

Outputs 600 dpi grayscale PNG/TIFF and 1200 dpi line-art PNG/TIFF (LZW TIFF),
figure source CSV files, captions and a source manifest into the stage-3 figures folder.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-波兰GUS工作事故统计测量审计"
S3 = BASE / "阶段3-B-波兰GUS工作事故统计测量审计"
FIG = S3 / "figures"
FIG.mkdir(parents=True, exist_ok=True)

SHORT = {
    "Agriculture, forestry and fishing": "Agriculture, forestry, fishing",
    "Mining and quarrying": "Mining and quarrying",
    "Manufacturing": "Manufacturing",
    "Electricity, gas, steam and air conditioning supply": "Electricity, gas, supply",
    "Water supply; sewerage, waste management and remediation activities": "Water supply, waste",
    "Construction": "Construction",
    "Trade; repair of motor vehicles": "Trade, vehicle repair",
    "Transportation and storage": "Transportation, storage",
    "Accommodation and catering": "Accommodation, catering",
    "Information and communication": "Information, communication",
    "Financial and insurance activities": "Finance, insurance",
    "Real estate activities": "Real estate",
    "Professional, scientific and technical activities": "Professional, scientific",
    "Administrative and support service activities": "Administrative, support",
    "Public administration and defence; compulsory social security": "Public admin., defence",
    "Education": "Education",
    "Human health and social work activities": "Health, social work",
    "Arts, entertainment and recreation": "Arts, entertainment",
    "Other service activities": "Other services",
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(name):
    return name.replace("Δ", "").strip()


def save_gray(fig, stem, dpi, is_line):
    raw = FIG / f"_{stem}_{dpi}dpi_raw.png"
    fig.savefig(raw, dpi=dpi, facecolor="white", edgecolor="none")
    img = Image.open(raw).convert("L")
    png = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.png"
    tif = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.tif"
    img.save(png, format="PNG", dpi=(dpi, dpi))
    img.save(tif, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    raw.unlink()
    a = Image.open(png)
    b = Image.open(tif)
    assert a.mode == "L" and b.mode == "L", (a.mode, b.mode)
    assert a.size == b.size, (a.size, b.size)
    assert list(a.getdata()) == list(b.getdata()), "PNG/TIFF pixel mismatch"
    return {
        "png": png.name, "tif": tif.name, "pixels": list(a.size), "dpi": dpi,
        "mode": a.mode, "png_bytes": png.stat().st_size, "tif_bytes": tif.stat().st_size,
        "png_sha256": sha256(png), "tif_sha256": sha256(tif),
    }


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 7.5,
    "axes.titlesize": 8,
    "axes.labelsize": 7.5,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.5,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.4,
    "lines.markersize": 4.5,
    "savefig.facecolor": "white",
})

# ---------------- data ----------------
series = read_csv(S2 / "pl_main_series_2010_2025.csv")
occ = read_csv(S2 / "pl_occurrence_2022_2024.csv")
sec = read_csv(S2 / "pl_sections_2024_2025.csv")
esaw = read_csv(S2 / "pl_esaw_section_2024.csv")

years = [int(r["year"]) for r in series]
inj = [int(r["injured"]) for r in series]
fat = [int(r["fatal"]) for r in series]
assert years == list(range(2010, 2026))

# occurrence rows: keep one row per year (2023 identical across editions)
occ_main = [r for r in occ if not (r["occurrence_year"] == "2023" and r["source_edition"] == "2025 edition")]
occ_years = [int(r["occurrence_year"]) for r in occ_main]
diff_inj = [int(r["diff_injured"]) for r in occ_main]
diff_fat = [int(r["diff_fatal"]) for r in occ_main]
assert occ_years == [2022, 2023, 2024]

s25 = [r for r in sec if r["year"] == "2025"]
rates25 = sorted([(SHORT[clean(r["section_en"])], float(r["rate_total_per_1000"])) for r in s25],
                 key=lambda x: x[1], reverse=True)

esaw_rows = sorted([(SHORT[clean(r["section_en"])], float(r["ratio_esaw_nonfatal_over_gus_nonfatal"])) for r in esaw],
                   key=lambda x: x[1])

# Figure 1 source
f1_rows = []
for y, i, f in zip(years, inj, fat):
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Injured persons", "year": y, "value": i})
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal injuries", "year": y, "value": f})
for y, di, df in zip(occ_years, diff_inj, diff_fat):
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "Occurrence minus registration injured", "year": y, "value": di})
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "Occurrence minus registration fatal", "year": y, "value": df})
with open(FIG / "Figure1_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "year", "value"])
    w.writeheader()
    w.writerows(f1_rows)

# Figure 2 source
f2_rows = []
for name, rate in rates25:
    f2_rows.append({"figure": "Figure2", "panel": "A", "series": "Published total rate 2025 per 1000", "section": name, "value": f"{rate:.2f}"})
for name, ratio in esaw_rows:
    f2_rows.append({"figure": "Figure2", "panel": "B", "series": "ESAW/GUS non-fatal ratio 2024", "section": name, "value": f"{ratio:.4f}"})
with open(FIG / "Figure2_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "section", "value"])
    w.writeheader()
    w.writerows(f2_rows)

# ---------------- Figure 1 ----------------
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(6.0, 4.6), gridspec_kw={"height_ratios": [1.5, 1.0], "hspace": 0.55}
)
ax1.plot(years, inj, color="black", marker="o", linestyle="-", label="Injured persons (left)")
ax1.set_ylabel("Injured persons")
ax1.set_xlabel("Year")
ax1.set_ylim(55000, 100000)
ax1.yaxis.set_major_locator(MultipleLocator(10000))
ax1.set_xticks(years)
ax1.tick_params(axis="x", labelsize=6.5)
ax1.grid(axis="y", color="0.85", linewidth=0.5)
ax1.spines["top"].set_visible(False)

ax1r = ax1.twinx()
ax1r.plot(years, fat, color="0.45", marker="s", linestyle="--", label="Fatal injuries (right)")
ax1r.set_ylabel("Fatal injuries")
ax1r.set_ylim(120, 500)
ax1r.yaxis.set_major_locator(MultipleLocator(50))
ax1r.spines["top"].set_visible(False)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax1r.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="lower left", frameon=False, ncol=2)

bars = ax2.bar(occ_years, diff_inj, width=0.55, color="0.75", edgecolor="black", linewidth=0.6, label="Injured persons (left)")
for b, v in zip(bars, diff_inj):
    ax2.text(b.get_x() + b.get_width() / 2, v - 60, f"{v:,}", ha="center", va="top", fontsize=6.5)
ax2.axhline(0, color="0.4", linewidth=0.6)
ax2.set_ylabel("Injured difference")
ax2.set_xlabel("Occurrence year")
ax2.set_ylim(-1550, 200)
ax2.yaxis.set_major_locator(MultipleLocator(300))
ax2.set_xticks(occ_years)
ax2.grid(axis="y", color="0.85", linewidth=0.5)
ax2.spines["top"].set_visible(False)

ax2r = ax2.twinx()
ax2r.plot(occ_years, diff_fat, color="black", marker="^", linestyle="-", label="Fatal injuries (right)")
for x, v in zip(occ_years, diff_fat):
    ax2r.annotate(f"{v:+d}", xy=(x, v), xytext=(0, 6 if v >= 0 else -12), textcoords="offset points",
                  ha="center", fontsize=6.5)
ax2r.set_ylabel("Fatal difference")
ax2r.set_ylim(-80, 60)
ax2r.yaxis.set_major_locator(MultipleLocator(20))
ax2r.spines["top"].set_visible(False)

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.13, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.11, right=0.89, top=0.95, bottom=0.14)
fig1_meta = {
    "600_gray": save_gray(fig, "Figure1", 600, False),
    "1200_line": save_gray(fig, "Figure1", 1200, True),
}
plt.close(fig)

# ---------------- Figure 2 ----------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 4.8), gridspec_kw={"wspace": 0.55})

names1 = [n for n, _ in rates25][::-1]
vals1 = [v for _, v in rates25][::-1]
ax1.barh(names1, vals1, color="0.65", edgecolor="black", linewidth=0.5)
for y, v in enumerate(vals1):
    ax1.text(v + 0.15, y, f"{v:.2f}", va="center", fontsize=5.8)
ax1.set_xlabel("Rate per 1,000 employed (2025)")
ax1.set_xlim(0, 19)
ax1.tick_params(axis="y", labelsize=5.8)
ax1.grid(axis="x", color="0.88", linewidth=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.set_title("2025 published total rate by section", fontsize=7.5)

names2 = [n for n, _ in esaw_rows][::-1]
vals2 = [v for _, v in esaw_rows][::-1]
ax2.barh(names2, vals2, color="0.8", edgecolor="black", linewidth=0.5)
for y, v in enumerate(vals2):
    ax2.text(v + 0.0012, y, f"{v:.4f}", va="center", fontsize=5.6)
ax2.set_xlabel("ESAW / GUS non-fatal ratio (2024)")
ax2.set_xlim(0.94, 1.06)
ax2.axvline(1.0, color="0.4", linewidth=0.7, linestyle=":")
ax2.tick_params(axis="y", labelsize=5.8)
ax2.grid(axis="x", color="0.88", linewidth=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.set_title("2024 ESAW-to-GUS non-fatal ratio", fontsize=7.5)

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.32, 1.07, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.20, right=0.97, top=0.92, bottom=0.09)
fig2_meta = {
    "600_gray": save_gray(fig, "Figure2", 600, False),
    "1200_line": save_gray(fig, "Figure2", 1200, True),
}
plt.close(fig)

captions = """# Figure captions

Figure 1. Headline series and year-basis differences, Poland, 2010–2025. Panel A shows injured persons (left axis) and fatal injuries (right axis) for 2010–2025 from annual editions. Panel B shows the difference between occurrence-year and registration-year counts for injured persons (bars, left axis) and fatal injuries (markers, right axis) for 2022–2024. Data are from the 2025 edition tables and annual report (GUS, 2026a) and the 2024 edition (GUS, 2025).

Figure 2. Section-level rates and external comparison, 2025 and 2024. Panel A shows published total rates per 1,000 employed persons by NACE section for 2025 in descending order. Panel B shows the ratio of Eurostat ESAW non-fatal counts to GUS non-fatal counts by NACE section for 2024 (range 0.9569 to 0.9969). Data are from the 2025 edition (GUS, 2026a) and Eurostat ESAW datasets hsw_n2_01 and hsw_n2_02 (Eurostat, 2026).
"""
(FIG / "figure_captions.md").write_text(captions, encoding="utf-8")

sources = {
    "generated_at": "2026-12-31",
    "script": str(Path(__file__).resolve().relative_to(BASE)),
    "script_sha256": sha256(Path(__file__)),
    "input_panels": {
        n: {"bytes": (S2 / n).stat().st_size, "sha256": sha256(S2 / n)}
        for n in [
            "pl_main_series_2010_2025.csv",
            "pl_occurrence_2022_2024.csv",
            "pl_sections_2024_2025.csv",
            "pl_esaw_section_2024.csv",
        ]
    },
    "source_csv": {
        n: {"rows": (FIG / n).read_text(encoding="utf-8").count("\n"),
            "bytes": (FIG / n).stat().st_size, "sha256": sha256(FIG / n)}
        for n in ["Figure1_source.csv", "Figure2_source.csv"]
    },
    "captions": {"bytes": (FIG / "figure_captions.md").stat().st_size,
                 "sha256": sha256(FIG / "figure_captions.md")},
    "Figure1": fig1_meta,
    "Figure2": fig2_meta,
}
(FIG / "figure_sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for figname, meta in (("Figure1", fig1_meta), ("Figure2", fig2_meta)):
    for key, m in meta.items():
        print(figname, key, m["pixels"], m["mode"], m["png_bytes"], m["tif_bytes"])
print("captions bytes", sources["captions"]["bytes"])
print("done")
