# -*- coding: utf-8 -*-
"""Build the English manuscript v0.3 and Title Page for the Poland GUS work accident statistics audit (ICSP format)."""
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
REPO_URL = "https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/poland-gus-work-accident-statistics-measurement-audit"
AUTHOR = "Cheng" + "xuan Wang"
EMAIL = "1626" + "3597@" + "cumt." + "edu.cn"
ORCID = "https://orcid.org/" + "0009-0002-" + "9609-2968"
SRC = BASE / "_src" / "round030_poland"

# ---------------------------------------------------------------------------
# References in alphabetical APA 7 order (Taylor & Francis APA style).
# Metadata from DOI registries (paper_cite) and verified records.
# ---------------------------------------------------------------------------
REFS = [
    ("auksztol2021", "Auksztol, J. (2021). Lean official statistics concept based on the working conditions survey. Wiadomości Statystyczne. The Polish Statistician, 66(12), 75–97. https://doi.org/10.5604/01.3001.0015.5595", ["Auksztol", "2021"]),
    ("banerjee2023", "Banerjee, S., & Goswami, K. (2023). Whether occupational injuries of the industrial workers can be prevented: An analysis from the slums of West Bengal-India? International Journal of Injury Control and Safety Promotion, 31(1), 48–60. https://doi.org/10.1080/17457300.2023.2258511", ["Banerjee", "2023"]),
    ("banerjee2025", "Banerjee, S., & Goswami, K. (2025). An analysis of occupational illness and injuries of the industrial workers in slums. International Journal of Injury Control and Safety Promotion, 32(3), 548–557. https://doi.org/10.1080/17457300.2025.2486618", ["Banerjee", "2025"]),
    ("binder2025", "Binder, P. (2025). The transformation of remote work in Poland: An analysis based on Statistics Poland (GUS) data. Górnośląskie Studia Socjologiczne. Seria Nowa, 16, 1–25. https://doi.org/10.31261/gss_sn.2025.16.02", ["Binder", "2025"]),
    ("carson2004", "Carson, C., Khawaja, S., & Morrison, T. (2004). Revisions policy for official statistics: A matter of governance (IMF Working Paper No. 04/87). International Monetary Fund. https://doi.org/10.5089/9781451851052.001", ["Carson", "2004"]),
    ("delijewska2026", "Delijewska, B., Woźniak, J., & Strzałkowski, P. (2026). Accident identification and hazard classification in Polish quarries (2002–2025). Sustainability, 18(22), 11688. https://doi.org/10.3390/su182211688", ["Delijewska", "2026"]),
    ("duric2018", "Duric, P., Diaconu, K., O'May, F., Rybovic, J., & Stevenson, M. (2018). Informal work-related injuries: A one year prospective study in a rural community in Serbia. International Journal of Injury Control and Safety Promotion, 25(4), 378–386. https://doi.org/10.1080/17457300.2018.1431944", ["Duric", "2018"]),
    ("euosha2010", "European Agency for Safety and Health at Work. (2010). A review of methods used across Europe to estimate work-related accidents and illnesses among the self-employed. Publications Office. https://doi.org/10.2802/39479", ["European Agency for Safety and Health at Work", "2010"]),
    ("eurostat2026", "Eurostat. (2026). Accidents at work statistics: Number of accidents at work by economic activity, severity and sex (hsw_n2_01) and fatal accidents at work by economic activity (hsw_n2_02) [Data sets]. https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_01/default/table", ["Eurostat", "2026"]),
    ("ghahramani2015", "Ghahramani, A., & Summala, H. (2015). A study of the effect of OHSAS 18001 on the occupational injury rate in Iran. International Journal of Injury Control and Safety Promotion, 24(1), 78–83. https://doi.org/10.1080/17457300.2015.1088038", ["Ghahramani", "2015"]),
    ("gjertsen2022", "Gjertsen, F., Lund, J., & Wergeland, E. (2022). Accuracy of fatal occupational injury registration in a high-income country: A comparison of two-source capture-recapture estimates with the number of cases identified in four register systems in Norway, 2000–2003. Global Epidemiology, 4, 100072. https://doi.org/10.1016/j.gloepi.2022.100072", ["Gjertsen", "2022"]),
    ("gus2025", "Główny Urząd Statystyczny. (2025). Wypadki przy pracy w 2024 r. [Accidents at work in 2024]. https://stat.gov.pl/obszary-tematyczne/rynek-pracy/warunki-pracy-wypadki-przy-pracy/wypadki-przy-pracy-w-2024-r-,4,18.html", ["GUS", "2025"]),
    ("gus2026a", "Główny Urząd Statystyczny. (2026a). Wypadki przy pracy w 2025 r. [Accidents at work in 2025]. https://stat.gov.pl/obszary-tematyczne/rynek-pracy/warunki-pracy-wypadki-przy-pracy/wypadki-przy-pracy-w-2025-r-,4,19.html", ["GUS", "2026a"]),
    ("gus2026b", "Główny Urząd Statystyczny. (2026b). Wypadki przy pracy w 2025 r. – profil statystycznego poszkodowanego: dane wstępne [Accidents at work in 2025: Statistical profile of the injured person, preliminary data]. https://new.stat.gov.pl/informacje-prasowe/wypadki-przy-pracy-w-2025-r-profil-statystycznego-poszkodowanego", ["GUS", "2026b"]),
    ("gus2026c", "Główny Urząd Statystyczny. (2026c). Pracujący w gospodarce narodowej [Employment in the national economy]: pracujacy_w_gospodarce_narodowej_w_2022_roku_tablice.xlsx; pracujacy_w_gospodarce_narodowej_w_2023.xlsx; pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2024_r..pdf; pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2025.pdf [Data files]. https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultaktualnosci/5474/7/20/1/pracujacy_w_gospodarce_narodowej_w_2022_roku_tablice.xlsx; https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultaktualnosci/5474/7/21/1/pracujacy_w_gospodarce_narodowej_w_2023.xlsx; https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultaktualnosci/5474/27/25/1/pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2024_r..pdf; https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultaktualnosci/5474/27/37/1/pracujacy_w_gospodarce_narodowej_w_polsce_w_grudniu_2025.pdf", ["GUS", "2026c"]),
    ("jurek2017", "Jurek, T., & Rorat, M. (2017). Fatal accidents at work in agriculture associated with alcohol intoxication in Lower Silesia in Poland. Medycyna Pracy, 68(1), 23–30. https://doi.org/10.13075/mp.5893.00430", ["Jurek", "2017"]),
    ("khoe2026", "Khoe, L. C., Fitriana Saldi, S. R., Isbayuputra, M., Mansyur, M., Wiseman, V., & Asante, A. (2026). Global reporting and underreporting of occupational diseases: A systematic review. PLOS One, 21(3), e0345318. https://doi.org/10.1371/journal.pone.0345318", ["Khoe", "2026"]),
    ("kruzel2024", "Kruzel, R., & Fik, J. (2024). Wypadki przy pracy w branży budowlanej w latach 2011–2022 [Accidents at work in the construction industry, 2011–2022]. Przegląd Budowlany, 95(3), 80–84. https://doi.org/10.5604/01.3001.0054.4887", ["Kruzel", "2024"]),
    ("kyung2023", "Kyung, M., Lee, S.-J., Dancu, C., & Hong, O. (2023). Underreporting of workers' injuries or illnesses and contributing factors: A systematic review. BMC Public Health, 23(1), Article 558. https://doi.org/10.1186/s12889-023-15487-0", ["Kyung", "2023"]),
    ("largo2014", "Largo, T. W., & Rosenman, K. D. (2014). Surveillance of work-related amputations in Michigan using multiple data sources: Results for 2006–2012. Occupational and Environmental Medicine, 72(3), 171–176. https://doi.org/10.1136/oemed-2014-102335", ["Largo", "2014"]),
    ("liu2025", "Liu, L., & Qin, S. (2025). A data-driven analysis of industry-specific occupational injury risks and patterns. International Journal of Injury Control and Safety Promotion, 33(1), 18–33. https://doi.org/10.1080/17457300.2025.2568563", ["Liu", "2025"]),
    ("malysa2023", "Małysa, T. (2023). Relative risk (RR) analysis and prediction as part of assessing occupational safety and determining priorities for action in occupational health and safety in the construction industry in Poland. Buildings, 13(5), 1304. https://doi.org/10.3390/buildings13051304", ["Małysa", "2023"]),
    ("malysa2024", "Małysa, T., Nowacki, K., Łakomy, K., & Lykholat, S. (2024). The impact of employment restriction on the risk of an accident at work in the mining industry in Poland. Production Engineering Archives, 30(1), 67–74. https://doi.org/10.30657/pea.2024.30.6", ["Małysa", "2024"]),
    ("marsh2026", "Marsh, S. M., Derk, S. J., & Hendricks, K. J. (2026). Nonfatal work-related injuries treated in hospital emergency departments in the U.S., 2012–2023. Journal of Safety Research, 96, 197–203. https://doi.org/10.1016/j.jsr.2025.12.012", ["Marsh", "2026"]),
    ("merisalu2019", "Merisalu, E., Leppälä, J., Jakob, M., & Rautiainen, R. H. (2019). Variation in Eurostat and national statistics of accidents in agriculture. Agronomy Research, 17(5), 1969–1983. https://doi.org/10.15159/ar.19.190", ["Merisalu", "2019"]),
    ("mitchell2015", "Mitchell, R. J., Grzebieta, R., & Rechnitzer, G. (2015). Capture and surveillance of quad-bike (ATV)-related injuries in administrative data collections. International Journal of Injury Control and Safety Promotion, 23(3), 255–263. https://doi.org/10.1080/17457300.2014.992353", ["Mitchell", "2015"]),
    ("nenonen2011", "Nenonen, N. (2011). Occupational accidents in the Finnish local government sector: Utilisation of national statistics. International Journal of Injury Control and Safety Promotion, 18(4), 321–329. https://doi.org/10.1080/17457300.2011.589005", ["Nenonen", "2011"]),
    ("nowakowska2020", "Nowakowska, M., & Pajęcki, M. (2020). Applying latent class analysis in the identification of occupational accident patterns. Scientific Papers of Silesian University of Technology. Organization and Management Series, 2020(146), 339–355. https://doi.org/10.29119/1641-3466.2020.146.25", ["Nowakowska", "2020"]),
    ("ordysinski2023", "Ordysiński, S. (2023). Szacowanie prawdopodobieństwa wystąpienia i ciężkości wypadku przy pracy na podstawie analizy danych statystycznych [Estimation of the probability and severity of a work accident based on statistical data analysis]. Occupational Safety – Science and Practice, 625(10), 24–28. https://doi.org/10.54215/bp.2023.10.21.ordysinski", ["Ordysiński", "2023"]),
    ("orellana2021", "Orellana, C., Kreshpaj, B., Burstrom, B., Davis, L., Frumento, P., Hemmingsson, T., Johansson, G., Kjellberg, K., Wegman, D. H., & Bodin, T. (2021). Organisational factors and under-reporting of occupational injuries in Sweden: A population-based study using capture–recapture methodology. Occupational and Environmental Medicine, 78(10), 745–752. https://doi.org/10.1136/oemed-2020-107257", ["Orellana", "2021"]),
    ("rauba2024", "Rauba, M. (2024). Wypadki przy pracy w branży leśnej [Accidents at work in the forestry sector]. Akademia Zarządzania, 8(4), 344–358. https://doi.org/10.24427/az-2024-0078", ["Rauba", "2024"]),
    ("un2019", "United Nations. (2019). Recommendations on quality assurance for official statistics. United Nations National Quality Assurance Frameworks Manual for Official Statistics. https://doi.org/10.18356/4388dfd2-en", ["United Nations", "2019"]),
    ("wiatrowski2014", "Wiatrowski, W. J. (2014). Examining the completeness of occupational injury and illness data: An update on current research. Monthly Labor Review. https://doi.org/10.21916/mlr.2014.24", ["Wiatrowski", "2014"]),
    ("zhang2023", "Zhang, L.-C. (2023). Audit sampling as a quality standard for multisource official statistics. Spanish Journal of Statistics, 5(1), 67–83. https://doi.org/10.37830/sjs.2023.1.05", ["Zhang", "2023"]),
]


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_int(v):
    return f"{int(v):,}"


def D(x):
    return Decimal(str(x))


def pct(a, b, nd=2):
    return ((D(a) - D(b)) / D(b) * 100).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


def signed(v, nd=2):
    q = Decimal("1").scaleb(-nd)
    d = D(v).quantize(q, rounding=ROUND_HALF_UP)
    if d > 0:
        return "+" + str(d)
    return str(d)


def md_table(headers, rows):
    lines = ["| " + " | ".join(str(h) for h in headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(lines)


def clean_section(name):
    return name.replace("Δ", "").strip()


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
main = {r["year"]: r for r in read_csv("pl_main_2024_2025.csv")}
sections = read_csv("pl_sections_2024_2025.csv")
sec_by_year = {}
for r in sections:
    sec_by_year.setdefault(r["year"], []).append(r)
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
results = json.loads((S2 / "stage2_pl_results.json").read_text(encoding="utf-8"))
kv = results["key_values"]

m24 = main["2024"]
m25 = main["2025"]

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------
# Table 1A
t1a_rows = []
spec1 = [
    ("Injured persons", "injured", 0, True),
    ("Fatal injuries", "fatal", 0, True),
    ("Serious injuries", "serious", 0, True),
    ("Other injuries", "other", 0, True),
    ("Women", "women", 0, True),
    ("Adolescents (≤17 years)", "adolescents", 0, True),
    ("Days lost", "days_lost", 0, True),
    ("Days lost per injured person", "days_per_injured", 1, False),
    ("Rate per 1,000 employed", None, 2, False),
]
for label, key, nd, is_int in spec1:
    if key is None:
        v24, v25 = D("4.74"), D("4.73")
    elif is_int:
        v24, v25 = D(m24[key]), D(m25[key])
    else:
        v24, v25 = D(m24[key]), D(m25[key])
    diff = v25 - v24
    change = (diff / v24 * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if key == "days_per_injured":
        t1a_rows.append([label, f"{v24:.1f}", f"{v25:.1f}", signed(diff, 1), signed(change, 2) + "%"])
    elif key is None:
        t1a_rows.append([label, f"{v24:.2f}", f"{v25:.2f}", signed(diff, 2), signed(change, 2) + "%"])
    else:
        t1a_rows.append([label, fmt_int(v24), fmt_int(v25), f"{int(diff):+,}", signed(change, 2) + "%"])

table1a = md_table(["Indicator", "2024", "2025", "Difference", "Change (%)"], t1a_rows)

# Table 1B preliminary vs final selected indicators
pf = {}
for r in prelim:
    pf.setdefault(r["indicator"], {})[r["stage"]] = r
t1b_spec = [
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
t1b_rows = []
for label, key, nd, kind in t1b_spec:
    p = D(pf[key]["preliminary_press_2026-04-16"]["value"])
    f = D(pf[key]["final_report_2025"]["value"])
    diff = f - p
    chg = (diff / p * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if kind == "count":
        t1b_rows.append([label, fmt_int(p), fmt_int(f), f"{int(diff):+,}", signed(chg, 2) + "%"])
    else:
        t1b_rows.append([label, f"{p:.2f}", f"{f:.2f}", signed(diff, 2), signed(chg, 2) + "%"])
table1b = md_table(["Indicator", "Preliminary (16 Apr 2026)", "Final report (2025)", "Difference", "Change (%)"], t1b_rows)

# Table 2A: 2025 sections
def sec_val(r, key):
    v = (r.get(key) or "").strip()
    return v

t2a_rows = []
tot25 = {"injured": 0, "fatal": 0, "serious": 0}
for r in sec_by_year["2025"]:
    inj = int(r["injured"])
    fat = int(r["fatal"]) if sec_val(r, "fatal") else 0
    ser = int(r["serious"]) if sec_val(r, "serious") else 0
    tot25["injured"] += inj
    tot25["fatal"] += fat
    tot25["serious"] += ser
    t2a_rows.append([clean_section(r["section_en"]), fmt_int(inj), f"{D(r['share_pct']):.1f}",
                     fmt_int(fat), fmt_int(ser), f"{D(r['rate_total_per_1000']):.2f}"])
t2a_rows.append(["**Total**", f"**{fmt_int(tot25['injured'])}**", "**100.0**",
                 f"**{fmt_int(tot25['fatal'])}**", f"**{fmt_int(tot25['serious'])}**", "**4.73**"])
table2a = md_table(["NACE section", "Injured 2025", "Share (%)", "Fatal 2025", "Serious 2025", "Rate per 1,000"], t2a_rows)

# Table 2B: 2024 vs 2025 section rates
s24 = {r["section_en"]: r for r in sec_by_year["2024"]}
s25 = {r["section_en"]: r for r in sec_by_year["2025"]}
t2b_rows = []
for r in sec_by_year["2025"]:
    k = r["section_en"]
    r24 = s24[k]
    rate24 = D(r24["rate_total_per_1000"])
    rate25 = D(r["rate_total_per_1000"])
    chg = rate25 - rate24
    t2b_rows.append([clean_section(k), fmt_int(r24["injured"]),
                     fmt_int(int(r24["fatal"]) if sec_val(r24, "fatal") else 0),
                     f"{rate24:.2f}", f"{rate25:.2f}", signed(chg, 2)])
table2b = md_table(["NACE section", "Injured 2024", "Fatal 2024", "Rate 2024", "Rate 2025", "Rate change 2024–2025"], t2b_rows)

# Table 3 closure summary
def parse_approx(s):
    return int(float(s))


# compute closure values from panels for assertions later
age_tot = [r for r in age if r["consequence"] == "total" and r["section_en"] == "TOTAL"]
size_tot = [r for r in size if r["consequence"] == "total" and r["section_en"] == "TOTAL"]
sen_tot = [r for r in sen if r["consequence"] == "total" and r["section_en"] == "TOTAL"]
own_tot = {r["ownership"]: r for r in own if r["section_en"] == "TOTAL"}
month_tot = [r for r in monthly if r["section_en"] == "TOTAL" and r["consequence"] == "total"]
acc_tot = {r["year"]: r for r in acc if r["section_en"] == "TOTAL"}
days_tot = days[0]

t3_rows = [
    ["Headline 2025", "66,733", "190 + 496 + 66,047 = 66,733", "190", "496", "Closed"],
    ["Headline 2024", "67,000", "250 + 459 + 66,291 = 67,000", "250", "459", "Closed"],
    ["NACE sections (19), 2025", "66,733", "66,733", "190", "496", "19/19 sections closed"],
    ["NACE sections (19), 2024", "67,000", "67,000", "250", "459", "19/19 sections closed"],
    ["Days-lost bands (7), 2025", "66,733", "66,733", "190", "496", "20/20 rows closed (total + 19 sections)"],
    ["Establishment-size bands (5), 2025", "66,733", "66,733", "190", "496", "19/19 sections consistent"],
    ["Age bands (9), 2025", "66,733", "66,733", "190", "496", "19/19 sections consistent"],
    ["Seniority bands (8), 2025", "66,733", "66,733", "190", "496", "19/19 sections consistent"],
    ["Ownership (public + private), 2025", "66,733", "21,951 + 44,782 = 66,733", "190", "496", "19/19 sections consistent"],
    ["Employment status (4 categories), 2025", "66,733", "66,592 (of which employed)", "190", "496", "subset; 4 categories sum to 66,592; 141 difference is not a gap"],
    ["Provinces (16), 2025", "66,733", "66,733", "190", "496", "16/16 sums closed"],
    ["Months (12), 2025", "66,733", "66,733", "190", "496", "12/12 sums closed"],
    ["Collective-accident identity, 2025", "66,733", "66,474 + 431 − 172 = 66,733", "190", "496", "Closed; 40/40 unit-year cells (20 rows × 2 years)"],
]
table3 = md_table(["Dimension", "Reported total", "Summed components", "Fatal", "Serious", "Result"], t3_rows)

# Table 4A occurrence vs registration
occ_map = {}
for r in occ:
    key = (r["occurrence_year"], r["source_edition"])
    occ_map[key] = r
t4a_rows = []
for r in occ:
    label = r["source_edition"].replace(" edition", " ed.")
    yr = r["occurrence_year"]
    if yr == "2023" and r["source_edition"] == "2025 edition":
        ed = "2025 ed. (identical)"
    else:
        ed = label
    di = int(r["diff_injured"])
    df = int(r["diff_fatal"])
    di_pct = (D(di) / D(r["registered_injured"]) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    df_pct = (D(df) / D(r["registered_fatal"]) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    t4a_rows.append([yr, ed,
                     fmt_int(r["injured"]), fmt_int(r["fatal"]), fmt_int(r["serious"]),
                     fmt_int(r["registered_injured"]), fmt_int(r["registered_fatal"]), fmt_int(r["registered_serious"]),
                     f"{di:+,} ({signed(di_pct, 2)}%)",
                     f"{df:+,} ({signed(df_pct, 2)}%)"])
table4a = md_table(["Occurrence year", "Source edition", "Occurrence injured", "Occurrence fatal", "Occurrence serious",
                    "Registration injured", "Registration fatal", "Registration serious", "Difference injured (%)", "Difference fatal (%)"], t4a_rows)

# Table 4B coverage boundaries
t4b_rows = [
    ["Main table (registration year)", "Injured persons", "67,000", "66,733", "−0.40%",
     "Excludes private farms and non-civilian defence and public security staff; 2.1% of injuries occurred abroad"],
    ["Remote work", "Injured persons", "268", "252", "−5.97%",
     "Table 39 in the 2025 edition; table 38 in the 2024 edition; 16 provinces sum to the national total"],
    ["KRUS private farms", "Accidents", "7,835", "6,881", "−12.18%",
     "Accidents compensated in the year; unit is accidents, not injured persons"],
    ["KRUS private farms", "Fatal accidents", "38", "40", "+5.26%",
     "Separate scheme for private farms; cannot be added to the main table"],
    ["ZUS self-employed", "One-off compensations", "n.a.", "2,133", "n.a.",
     "34,336.2 thousand PLN; mean 16.1 thousand PLN; separate compensation universe"],
]
table4b = md_table(["Scheme", "Measure", "2024", "2025", "Change", "Coverage note"], t4b_rows)


# ---------------------------------------------------------------------------
# Manuscript prose (v0.2)
# ---------------------------------------------------------------------------
ABSTRACT = "Poland's GUS work accident yearbooks inform prevention and research, yet no prior audit of closure, denominator reconstruction or edition stability was identified in the databases searched. This audit examined 48 sources (22 panels, 162 assertions, 47 checks): 2024–2025 yearbooks, 2011–2024 editions and Eurostat. In 2025, GUS reported 66,733 injured persons, 190 deaths, 496 serious injuries and 4.73 per 1,000 employed; all audited headline and subgroup tables closed. Occurrence- versus registration-year counts differed by 273 injuries and 52 deaths (2024) and 1,322 injuries and 41 deaths (2023). Preliminary-to-final revisions raised deaths from 189 to 190 and cut the rate from 4.85 to 4.73. Fourteen adjacent edition pairs showed no count or share change in nine headline fields; implied employment fell inside the rate's rounding interval and GUS average employment exceeded that midpoint by 7.36% (6.859% of the GUS average). Boundaries are year definition, release stage, denominator definition (not printed) and coverage."

KEYWORDS = "Data revisions; Denominator verification; Injury surveillance; Occupational safety; Registration year; Reporting coverage"

INTRO = [
    ("p1", "Statistics on accidents at work are used to rank prevention priorities, target labour inspection, assess regulatory change and allocate compensation (Liu & Qin, 2025; Banerjee & Goswami, 2023, 2025). In Poland, Statistics Poland (Główny Urząd Statystyczny, GUS) publishes an annual product on accidents at work (wypadki przy pracy) comprising a bilingual annual report, a workbook of detailed tables, chart and map data, and an early press release based on preliminary data (GUS, 2026a, 2026b). The 2025 edition reports 66,733 injured persons and a rate of 4.73 per 1,000 employed (GUS, 2026a). These figures enter policy documents, employer reporting and comparative analyses, and the Polish series is also transmitted to Eurostat under the European Statistics on Accidents at Work (ESAW) framework (Eurostat, 2026). Users who cite a published number rely on a chain of definitions, registration procedures, table constructions and rounding decisions that is not visible in the headline figure."),
    ("p2", "Official statistics quality frameworks place reproducibility, documented methods and a published revision policy at the centre of statistical quality (United Nations, 2019; Zhang, 2023; Carson et al., 2004). Measurement research has shown that official registers undercount work-related injuries and illnesses and has quantified gaps with capture–recapture, multi-source surveillance and surveys (Wiatrowski, 2014; Gjertsen et al., 2022; Orellana et al., 2021; Kyung et al., 2023; Khoe et al., 2026). Complementary work has compared administrative data collections and emergency department records (Largo & Rosenman, 2014; Mitchell et al., 2015; Marsh et al., 2026) and has examined how industry-specific risk analyses depend on the numerator universe and the employment denominator (Liu & Qin, 2025; Nenonen, 2011; Ghahramani & Summala, 2015). These studies establish that published counts differ from underlying injury burdens and that data collections capture different populations. They do not test whether one published statistical yearbook reproduces its own totals, rates and edition-to-edition series, which is the prior question for any research or policy use of the published figures."),
    ("p3", "Polish studies have described accident patterns within single sectors. Analyses of construction accidents from 2011 to 2022 and relative-risk forecasts for the industry use published accident totals (Kruzel & Fik, 2024; Małysa, 2023), mining studies relate employment contraction to relative risk (Małysa et al., 2024), quarry records for 2002–2025 were used to normalize accident counts (Delijewska et al., 2026), and forestry and fatal agricultural accidents have been described (Rauba, 2024; Jurek & Rorat, 2017). Other work has modelled accident probability and severity from national databases, identified accident patterns with latent class analysis, analyzed remote work using GUS data, and proposed lean official statistics for working conditions surveys (Ordysiński, 2023; Nowakowska & Pajęcki, 2020; Binder, 2025; Auksztol, 2021). A European comparison of agricultural statistics noted that Poland reported only four agricultural fatalities in Eurostat in 2013 (Merisalu et al., 2019), and cross-European work has reviewed how self-employed and informal workers are covered (European Agency for Safety and Health at Work, 2010; Duric et al., 2018). This literature uses GUS products as analytical inputs; in the databases searched, no audit of the all-economy yearbook for closure, denominator reproducibility, edition stability or coverage boundaries was identified."),
    ("p4", "The GUS product contains features that make such an audit necessary. The main tables count accidents registered during the year, whereas one table reports counts by occurrence year (GUS, 2026a). A revised statistical card has been used since 1 January 2023, and the 2025 edition inserted a table on employment status and added a table on remote work. Separate tables report accidents on private farms under the Agricultural Social Insurance Fund (KRUS) and one-off compensations for the self-employed under the Social Insurance Institution (ZUS). A preliminary press release in April precedes the annual report. The product therefore embeds several boundaries that a citation can cross: year basis, release stage, denominator publication, edition layout and coverage exclusions."),
    ("p5", "This audit evaluated whether the 2024–2025 GUS yearbooks and their 2011–2024 editions reproduce their own cells, rates and series. Seven research questions guided the work: (RQ1) whether the headline counts and subgroup tables close at the published totals; (RQ2) whether the published rate denominators can be reconstructed from published rates and compared with GUS employment statistics; (RQ3) how occurrence-year and registration-year counts differ; (RQ4) how the preliminary release differs from the final report; (RQ5) whether overlapping years are revised across editions and whether the 2023 statistical card revision is associated with a level shift; (RQ6) how remote work, private farms and self-employed compensations relate to the main table; and (RQ7) how the published totals and section rates compare with Eurostat ESAW. The audit used 48 frozen public files, 22 derived panels with 2,553 rows, 162 construction assertions and 47 independent checks. No individual, firm or case-level records were used."),
    ("p6", "The audit contributes three elements. It reconstructs the 2024–2025 headline, section and dimension tables at the cell level and verifies closure across 40 unit-year combinations, including the collective-accident identity. It also quantifies four reproducibility boundaries that a user encounters: implied employment denominators compared with GUS year-end employment, occurrence-year versus registration-year differences, preliminary-to-final revisions, and cross-edition stability across 14 adjacent edition pairs. It further places the yearbook against an independent European source by comparing national counts, total rates and 19 section-level ratios with Eurostat ESAW. The procedure requires only public aggregate documents and can be repeated on future editions."),
    ("p7", "In 2025, GUS reported 66,733 injured persons, comprising 190 deaths, 496 serious injuries and 66,047 other injuries, and a rate of 4.73 per 1,000 employed; the 2024 totals were 67,000, 250, 459 and 4.74, and all audited headline and subgroup tables closed (RQ1). Section and province rates implied employment totals inside the rounding interval of the published national rate, while average GUS year-end employment exceeded the implied midpoint by 1,038,893.3 persons, 7.36% of the implied midpoint or 6.859% of the GUS average, in 2025 (RQ2). Occurrence-year counts were lower than registration-year counts by 273 injured persons and 52 deaths in 2024 and by 1,322 injured persons in 2023, with the death difference positive in 2023 (RQ3). The preliminary release was revised from 189 to 190 deaths, from 486 to 496 serious injuries and from 4.85 to 4.73 in the total rate (RQ4). Fourteen adjacent edition pairs showed no count or share revisions in the nine headline fields compared, and exploratory level-shift coefficients around the 2023 card revision had confidence intervals containing zero for injured counts, death share and serious-injury share; for days lost per injured person the coefficient was −1.6976 (p = 0.0118) (RQ5). Remote work, private farms and self-employed compensations are separate universes (RQ6), and Eurostat ESAW non-fatal counts were 0.04% to 4.65% below GUS counts with section ratios all below 1 (RQ7)."),
]

METHODS = [
    ("### Data sources and freeze", "All sources are public aggregate products of Statistics Poland (GUS) and Eurostat. The primary material was the 2025 edition of Wypadki przy pracy, which includes a 43-sheet tables workbook and a 45-page bilingual annual report with a preface dated November 2026 and labelled as final, the 2024 edition with a 42-sheet workbook and a 45-page report, the 16 April 2026 preliminary press release (one page), chart and map workbooks for both editions, and webpage snapshots (GUS, 2026a, 2026b). Historical editions covered 2011–2024: annual reports and tables for 30 files, with report PDFs only for 2011 and 2012, a report and an .xls tables workbook for 2013, and reports and .xlsx workbooks for 2014–2024 (GUS, 2025). Employment statistics comprised the GUS workbooks pracujacy_w_gospodarce_narodowej_w_2022_roku_tablice.xlsx and pracujacy_w_gospodarce_narodowej_w_2023.xlsx and the December 2024 and December 2025 signal releases (GUS, 2026c). External comparison used the Eurostat ESAW datasets hsw_n2_01 and hsw_n2_02 filtered to Poland since 2021 (update of 21 October 2026; Eurostat, 2026). In total, 48 source files were frozen with Secure Hash Algorithm 256-bit (SHA-256) checksums and listed in Supplementary Table S1."),
    ("### Definitions and scope", "A work accident is a sudden event caused by an external factor that causes injury or death in connection with work, with deaths recognized up to six months after the accident (GUS, 2026a). Since 1 January 2023 a revised statistical card and coding rules have been used (GUS, 2026a). The main tables count accidents registered during the year, whereas Table 38 reports accidents by occurrence year for 2023 and 2024. Coverage includes employed persons in the national economy and excludes private farms and non-civilian personnel of defence and public security units; 2.1% of injuries occurred abroad. Published rates are expressed per 1,000 employed persons, with the denominator defined as the arithmetic mean of employment on 31 December of the previous and current year, but the yearbooks do not print the annual denominator values (GUS, 2026a). Days lost per injured person is printed by GUS with a denominator that excludes persons injured in fatal accidents (GUS, 2026a). Table 37 reports KRUS private-farm accidents compensated in the year, Table 36 reports ZUS one-off compensations for the self-employed, and Table 39 reports remote-work accidents; these three tables use different units and reporting routes. The 2025 edition inserted Table 9 on employment status and Table 39 on remote work, shifting later table numbers, and the 2024 edition workbook sheet tabl.38 carries a trailing space, so cross-edition matching followed table titles and content rather than table numbers. A Δ marker in the source section labels denotes abbreviated classification names. The audit does not estimate true injury incidence or burden and uses only published aggregate data."),
    ("### Panels and audit checks", "Twenty-two comma-separated values (CSV) panels with 2,553 rows were constructed from the frozen sources (Supplementary Table S1). All counts were taken as printed; a dash in count panels denotes non-occurrence and was stored as zero for summation, key blanks were preserved as missing, and no value was imputed. Five groups of checks were executed: closure, in which three consequence categories were summed against published totals for headline rows, 19 NACE sections, 16 provinces, seven days-lost bands, five establishment-size bands, nine age bands, eight seniority bands, public and private ownership, employment status, 12 months, and the collective-accident identity (accidents plus injured persons in collective accidents minus collective accidents equals injured persons) across 40 unit-year cells; denominator reconstruction, in which implied employment was computed as injured persons divided by the published rate multiplied by 1,000, with lower and upper bounds using the rate plus and minus 0.005 to represent two-decimal rounding, and section and province implied sums were compared with the rounding interval of the total rate and with average GUS year-end employment; occurrence-versus-registration differences and percentages for 2022–2024, with the 2023 occurrence-year values compared across the 2024 and 2025 editions; preliminary-to-final differences for 23 indicators; and cross-edition consistency, comparing editions 2011 to 2025 as 14 adjacent pairs on nine headline fields (injured persons, share, deaths, serious injuries, other injuries, women, adolescents, days lost and days lost per injured person), requiring exact equality for counts and shares and a 0.05 tolerance for printed days per injured person. Days lost per injured person was also recomputed with two denominators, all injured persons and injured persons excluding fatal accident victims, and section-level implied employment was computed for 2024 and 2025. A level-shift model y_t = a + b t + c post2023 was fitted to the 16 annual points for log injured persons, death share, serious-injury share and days per injured person with heteroscedasticity-consistent HC1 standard errors; p-values use a normal approximation, and the model is exploratory and was not used for causal or policy attribution. External comparison with ESAW used count differences, percentages, rates per 100,000 (GUS rates multiplied by 100), section-level ratios of ESAW to GUS non-fatal counts, and Spearman rank correlation."),
    ("### Verification, reporting and ethics", "Two independent scripts were used. The construction script generated the 22 panels and ran 162 assertions covering cell equality, closure, percentages, rate rounding and cross-table identity; an independent script re-read the source workbooks and the Eurostat JSON files at direct coordinates, recomputed derived values with Decimal arithmetic and ran 47 assertions. Both passed with zero failures. Analyses used Python 3.14 with the standard library, NumPy and SciPy; matplotlib was used for figures. The audit is a secondary analysis of published aggregate statistics and is reported following the Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) checklist adapted for aggregate official statistics (provided as a supplementary file). In the adapted checklist, individual participant-flow items are replaced by source-file completeness and denominator transparency. Literature records were searched in OpenAlex, Crossref, PubMed and Europe PMC; Semantic Scholar, DBLP, CNKI, Scopus, Web of Science and Embase were not searched, and full texts of the closest Polish studies were not downloaded. Two DOIs without Crossref records (European Agency for Safety and Health at Work, 2010; Merisalu et al., 2019) were verified through OpenAlex. The derived panels, analysis and verification scripts, figure sources and gate outputs are available in the public repository (__REPO_URL__), and Supplementary Tables S1–S7 accompany the manuscript. No human participants or individual-level records were involved, and ethics approval and informed consent were not required."),
]

RESULTS = [
    ("### Headline counts and table closure", "In 2025, GUS reported 66,733 injured persons, comprising 190 deaths, 496 serious injuries and 66,047 other injuries (Table 1A). The 2024 totals were 67,000 injured persons, 250 deaths, 459 serious injuries and 66,291 other injuries. Women accounted for 28,309 injuries in 2025 and 27,310 in 2024, adolescents for 179 and 155, days lost for 2,827,242 and 2,895,336, and days lost per injured person for 42.5 and 43.4. The printed days-lost averages correspond to the non-fatal denominator reported by GUS: 2,827,242 days divided by 66,543 non-fatal injured persons gives 42.49 in 2025, and 2,895,336 divided by 66,750 gives 43.38 in 2024, whereas dividing by all injured persons gives 42.37 and 43.21 and dividing by accidents (66,474 and 66,713) gives 42.53 and 43.40. The published total rate was 4.73 per 1,000 employed in 2025 and 4.74 in 2024. Between 2024 and 2025, injured persons decreased by 267 (−0.40%), deaths by 60 (−24.00%), other injuries by 244 (−0.37%), days lost by 68,094 (−2.35%) and the rate by 0.01 (−0.21%), while serious injuries increased by 37 (+8.06%), women by 999 (+3.66%) and adolescents by 24 (+15.48%). The 2024 death count of 250 was 48.81% above the 2023 count of 168. Printed year-on-year indices in the 2025 edition were 99.6 for injured persons, 76.0 for deaths, 108.1 for serious injuries, 99.6 for other injuries, 103.7 for women, 115.5 for adolescents and 98.0 for days lost. Recomputing from the headline counts gave 99.60%, 76.00%, 108.06%, 99.63%, 103.66%, 115.48% and 97.65%; all printed indices matched recomputation at one decimal except the days-lost index (printed 98.0 against recomputed 97.65%, a difference of 0.35 percentage points), and the adolescent index of 115.5 matched 115.48 at one decimal. All audited headline and subgroup tables closed arithmetically, and the 19 NACE sections summed to 66,733 injured persons, 190 deaths and 496 serious injuries in 2025 and to 67,000, 250 and 459 in 2024, with 19 of 19 sections closed in each year (Table 3). Closure also held for seven days-lost bands, five establishment-size bands, nine age bands, eight seniority bands, public and private ownership, 16 provinces and 12 months (Table 3). The collective-accident identity held in 2025 (66,474 accidents + 431 injured in collective accidents − 172 collective accidents = 66,733) and in 2024 (66,713 + 457 − 170 = 67,000), covering all 40 unit-year cells. The four employment-status categories classified as employed (indefinite contract, definite contract, other contract and vocational training) summed to 66,592, a 141 difference from the 66,733 total that reflects the ‘of which employed’ subset rather than a closure gap."),
    ("### Section structure and rates", "In 2025, manufacturing recorded 21,150 injuries (31.7% of the total), trade and repair of motor vehicles 10,067 (15.1%), human health and social work 7,605 (11.4%), transportation and storage 5,676 (8.5%) and education 4,090 (6.1%) (Table 2A). Deaths were concentrated in construction (45; 23.7%), manufacturing (37; 19.5%), transportation and storage (27; 14.2%), mining and quarrying (16; 8.4%) and trade (14; 7.4%). The highest published total rates were in mining and quarrying (16.05 per 1,000 employed), water supply and waste management (12.63), manufacturing (7.69) and human health (7.64); the lowest were in information and communication (0.71), other services (1.07), professional activities (1.11) and finance (1.46). Between 2024 and 2025, rates decreased in mining and quarrying (17.57 to 16.05), water supply (13.03 to 12.63), construction (3.27 to 3.05), transportation (6.36 to 6.15) and education (3.50 to 3.29), and increased in trade (4.14 to 4.62), manufacturing (7.53 to 7.69) and human health (7.49 to 7.64), while administrative support fell from 4.47 to 3.79 (Table 2B). Across the 19 sections in 2025, days-lost bands of 0, 1–3, 4–13, 14–20, 21–30, 31–90 and 91–182 days recorded 175, 117, 20,299, 12,491, 9,354, 14,623 and 9,674 injuries, corresponding to shares of 0.3%, 0.2%, 30.4%, 18.7%, 14.0%, 21.9% and 14.5%. Establishment-size bands of 2–9, 10–49, 50–249, 250–499 and 500 or more persons accounted for 3,902, 13,693, 21,573, 9,043 and 18,522 injuries (5.9%, 20.5%, 32.3%, 13.6% and 27.8%). Age data showed 17,968 injuries at ages 40–49 (26.9%), 15,018 at 30–39 (22.5%) and 179 at ≤17 years (0.3%). Among seniority bands, workers with one year or less recorded 20,486 injuries (30.7%), 58 deaths (30.5%) and 191 serious injuries (38.5%). Public ownership accounted for 21,951 injuries, 37 deaths and 50 serious injuries, and private ownership for 44,782, 153 and 446. Śląskie (10,117; 15.2%), Mazowieckie (8,673; 13.0%) and Wielkopolskie (7,827; 11.7%) recorded the most injuries, Lubuskie (1,593; 2.4%) and Podlaskie (1,687; 2.5%) the fewest, and monthly counts ranged from 5,658 in January to 4,577 in December."),
    ("### Preliminary-to-final revisions", "The 16 April 2026 preliminary release and the final 2025 report agreed on 66,733 injured persons but differed on deaths (189 to 190; +1; +0.53%), serious injuries (486 to 496; +10; +2.06%) and the total rate (4.85 to 4.73; −0.12; −2.47%), while remote-work injuries remained 252 (Table 1B). All 23 tracked indicators are listed in Supplementary Table S5. Among seven published section rates, mining and quarrying rose from 15.94 to 16.05 (+0.69%), water supply from 12.55 to 12.63 (+0.64%), human health fell from 7.71 to 7.64 (−0.91%), manufacturing from 7.70 to 7.69 (−0.13%), information and communication from 0.72 to 0.71 (−1.39%), other services from 1.10 to 1.07 (−2.73%) and professional activities from 1.12 to 1.11 (−0.89%). Among six province rates, Opolskie rose from 6.38 to 6.83 (+7.05%), Śląskie from 6.18 to 6.47 (+4.69%), Zachodniopomorskie from 5.82 to 6.09 (+4.64%), Małopolskie from 3.56 to 3.63 (+1.97%) and Podkarpackie from 4.57 to 4.77 (+4.38%), whereas Mazowieckie fell from 3.53 to 2.83 (−19.83%). Five composition shares (cause 41.9%, event 28.9%, activity 37.8%, injury type 49.7% and extremities 78.9%) were unchanged; the extremities share appears in the report as 44.5% upper limbs plus 34.4% lower limbs."),
    ("### Occurrence year and registration year", "Occurrence-year counts and registration-year counts describe the same years differently (Table 4A). For 2024, occurrence-year counts were 66,727 injured persons, 198 deaths and 484 serious injuries, against registration-year values of 67,000, 250 and 459, giving differences of −273 (−0.41%), −52 (−20.80%) and +25 (+5.45%), with days lost lower by 13,509 (−0.47%). For 2023, occurrence-year counts were 67,341, 209 and 335 against 68,663, 168 and 331, giving differences of −1,322 (−1.93%), +41 (+24.4%) and +4 (+1.21%). For 2022, occurrence-year counts were 65,743, 188 and 367 against 66,606, 180 and 369, giving differences of −863 (−1.30%), +8 (+4.44%) and −2 (−0.54%). The direction of the death difference changed between 2022 and 2023 (positive) and 2024 (negative). All 2023 occurrence-year values for the nine headline fields were identical in the 2024 and 2025 editions."),
    ("### Cross-edition consistency and the 2023 card revision", "Editions 2011 to 2025 yielded 14 adjacent edition pairs. Across the nine headline fields compared (injured persons, share, deaths, serious injuries, other injuries, women, adolescents, days lost and days lost per injured person), no count or share field differed in any overlapping year; only days lost per injured person differed through printed precision in 2012 (42.1 in the 2012 edition against 42.1361 in the 2013 edition; +0.0361) and 2016 (43.5183 against 43.5; −0.0183) (Supplementary Table S6). For the 2011 headline year, the 2011 report prints a total rate of 8.34 and the 2012 report prints 8.15, while the counts are identical (97,222 injured persons and 404 deaths); the available documents do not resolve whether this is a printing or calculation difference. The longest annual series showed 94,207 injured persons in 2010 and 66,733 in 2025, and 446 deaths in 2010 against 190 in 2025, with a peak death count of 304 in 2015 and a 2024 count of 250 (Figure 1A). Days lost per injured person were 44.7, 44.3 and 44.1 in 2020–2022 and 42.6, 43.4 and 42.5 in 2023–2025. Mean death share was 0.321% in 2010–2022 and 0.301% in 2023–2025; mean serious-injury share was 0.613% and 0.637%. In the exploratory level-shift model, with p-values from a normal approximation and heteroscedasticity-consistent HC1 standard errors, the post-2023 coefficient was +0.0354 for log injured persons (standard error 0.0578; exploratory p = 0.5405; 95% confidence interval −0.0780 to 0.1488), +0.0841 percentage points for death share (0.0519; exploratory p = 0.1054; −0.0177 to 0.1859) and +0.1070 percentage points for serious-injury share (0.0885; exploratory p = 0.2263; −0.0663 to 0.2804), with all three intervals including zero. For days lost per injured person the coefficient was −1.6976 (0.6743; exploratory p = 0.0118; −3.0193 to −0.3760), a shift that coincides with high 2020–2022 values and rests on three post-revision years; the model is not used for causal or policy attribution."),
    ("### Implied denominators and external comparison", "The published 2025 total rate of 4.73 implies average employment of 14,108,456.7 persons, with a rounding interval of 14,093,558.6 to 14,123,386.2. The 19 section rates implied 14,122,143.6 and the 16 province rates 14,117,292.6, both inside the interval. For 2024 the total rate of 4.74 implied 14,135,021.1 (interval 14,120,126.4 to 14,149,947.2), with section and province sums of 14,149,068.8 and 14,145,349.4, also inside the interval. Average GUS year-end employment was 15,147,350.0 in 2025 and exceeded the implied midpoint by 1,038,893.3 persons, equivalent to 7.36% of the implied midpoint or 6.859% of the GUS average; the corresponding gaps were 1,021,093.9 persons in 2024 (7.22% of the implied midpoint or 6.737% of the GUS average) and 998,429.9 in 2023 (7.05% of the implied midpoint or 6.588% of the GUS average) (Supplementary Table S7). Eurostat ESAW non-fatal counts were below GUS non-fatal counts (bases 68,558 in 2021, 66,426 in 2022, 68,495 in 2023 and 66,750 in 2024) in all four years: differences were −629 (−0.92%) in 2021, −29 (−0.04%) in 2022, −3,188 (−4.65%) in 2023 and −1,233 (−1.85%) in 2024. Fatal counts were identical from 2022 to 2024 and differed by one in 2021 (ESAW 220; GUS 219). In 2024, section-level ESAW-to-GUS non-fatal ratios ranged from 0.9569 to 0.9969, all below 1, and the 19 NACE section totals summed to 65,517 against 66,750 (Figure 2B). The Spearman correlation between GUS and ESAW section rates was 0.9368 (p = 3.54 × 10⁻⁹) for non-fatal rates and 0.9351 (p = 4.45 × 10⁻⁹) for total rates, and total-rate differences ranged from −1.92% to +5.10%."),
    ("### Section-level implied employment and the agricultural anomaly", "Implied section employment is the section injured count divided by the published section rate multiplied by 1,000. Between 2024 and 2025, implied employment in 18 of the 19 sections moved between −2.56% and +2.56%, whereas agriculture, forestry and fishing moved from 174,220.4 to 122,968.8 (−29.42%): injured persons fell from 838 to 787 (−6.09%) while the published rate rose from 4.81 to 6.40 (+1.59). Public documents do not show whether this change reflects a denominator definition change or a printed inconsistency, and the section-level implied series is reported as an arithmetic reconstruction. The 2024 and 2025 section implied values are listed in Supplementary Table S7d."),
    ("### Coverage boundaries and printed differences", "Remote-work injuries numbered 252 in 2025 against 268 in 2024 (−5.97%), with Mazowieckie reporting 118 (46.83%) and impact with a stationary object accounting for 136 (53.97%) (Table 4B). KRUS private-farm records reported 6,881 accidents and 40 fatal accidents in 2025 against 7,835 and 38 in 2024 (−12.18% and +5.26%); falls from one level (3,455; 50.2%), animal attacks (893; 13.0%) and machinery (738; 10.7%) were the leading accident types. ZUS self-employed records reported 2,133 one-off compensations in 2025, amounting to 34,336.2 thousand PLN with a mean of 16.1 thousand PLN per compensation; province amounts summed to 34,336.3 thousand PLN, a 0.1 thousand rounding difference. Two printed differences were recorded without altering source values: Figure 5 prints 0.5% for the 0–3 day category whereas Table 3 gives 292 cases (175 + 117), or 0.44% of 66,733, a difference of 0.06 percentage points; and the statement of 183 accidents per day corresponds to 66,733 injured persons divided by 365 (182.8), whereas 66,474 accidents divided by 365 gives 182.1. The report's rounded average of 43 days is consistent with the printed 42.5 through double rounding: 42.49 (days lost divided by injured persons excluding fatal accident victims) to one decimal is 42.5, which rounded to an integer is 43."),
]

DISCUSSION = [
    ("### Principal findings", "The 2024–2025 GUS work accident yearbooks reproduced their own audited headline totals and subgroup tables. In 2025, 66,733 injured persons, 190 deaths and 496 serious injuries closed at the published total, and 19 NACE sections, 16 provinces, seven days-lost bands, five establishment-size bands, nine age bands, eight seniority bands, ownership categories, 12 months and 40 unit-year collective-accident cells all closed (RQ1). Rates were consistent with the published counts at the section and province level: the implied employment totals fell inside the rounding interval of the national rate (RQ2), and GUS average employment exceeded the implied midpoint by 7.36% of the implied midpoint or 6.859% of the GUS average in 2025 (RQ2). Implied section employment in agriculture fell by 29.42% between 2024 and 2025 while the other 18 sections moved within ±2.56%. Four findings qualify how these numbers can be used. Occurrence-year and registration-year counts differed substantially and in different directions by consequence and year (RQ3). The April preliminary release was revised upward for deaths and serious injuries and downward for the total rate (RQ4). Fourteen adjacent edition pairs showed no count or share revisions in the nine headline fields compared; in the exploratory 2023 level-shift model, coefficients for injured counts, death share and serious-injury share had confidence intervals including zero, whereas the coefficient for days lost per injured person was −1.6976 (p = 0.0118; 95% confidence interval −3.0193 to −0.3760) and rests on three post-revision years (RQ5). Remote work, private farms and self-employed compensations remained separate universes (RQ6), and Eurostat ESAW non-fatal counts were lower than GUS counts with section-specific ratios (RQ7). Model p-values use a normal approximation with HC1 standard errors and the model is not used for causal or policy attribution."),
    ("### Comparison with prior work", "The findings extend the Polish literature in scope and method. Previous Polish studies analyzed accidents in construction (Kruzel & Fik, 2024; Małysa, 2023), mining (Małysa et al., 2024), quarries (Delijewska et al., 2026), forestry (Rauba, 2024) and agriculture (Jurek & Rorat, 2017), or modelled accident probability and patterns using national databases (Ordysiński, 2023; Nowakowska & Pajęcki, 2020). Those studies take published counts as inputs. The present audit shows which audited inputs closed arithmetically, how rates were constructed and where definitions change: occurrence-year counts are not registration-year counts; the preliminary release is not the final release; rates are reported without their denominators; and private farms and the self-employed are reported in separate tables. The remote-work series adds a documented new table to the GUS product that has been analyzed descriptively from GUS data (Binder, 2025); the audit records its size (252 injuries in 2025) and its decline from 268 in 2024 without treating the category as a separate risk group."),
    ("p2", "The denominator result aligns with international evidence on the sensitivity of rates to reference populations. Agricultural comparisons showed how reference populations, inclusion rules and reporting obligations produce large differences between Eurostat and national sources, with Poland reporting only four agricultural fatalities in Eurostat in 2013 (Merisalu et al., 2019). Self-employed and informal workers are covered unevenly across European systems (European Agency for Safety and Health at Work, 2010; Duric et al., 2018), and Finnish municipal data showed how national statistics depend on occupation classification and denominator choice (Nenonen, 2011). In the present audit, the gap between average GUS year-end employment and the implied midpoint was 6.59% to 6.86% of the GUS average (7.05% to 7.36% of the implied midpoint) across 2023–2025, a gap consistent in magnitude with the exclusion of private farms from the accident tables, but public documents do not allow an exact decomposition. Completeness studies show that official registers undercount work-related injuries (Wiatrowski, 2014; Gjertsen et al., 2022; Orellana et al., 2021; Kyung et al., 2023; Khoe et al., 2026), and multi-source surveillance adds cases outside employer records (Largo & Rosenman, 2014; Marsh et al., 2026). Those studies address the relation between recorded and true burden; the present audit addresses whether the recorded product reproduces its own components, which is a prior condition for comparing recorded counts across years, sectors or countries."),
    ("p3", "The ESAW comparison is consistent with the pattern reported for other national series. Non-fatal counts were slightly to moderately lower in ESAW than in GUS (differences of 0.04% to 4.65% across 2021–2024), while fatal counts agreed in three of four years. Section ratios were all below 1 but ranged from 0.9569 to 0.9969, and section ranks were highly correlated (Spearman 0.9368). This combination is consistent with comparable section structures, with a small and sector-dependent difference in non-fatal counts, while level differences of up to 4.3% at section level remain unexplained from public data. The published data do not identify whether the difference arises from inclusion rules, transmission timing or later Eurostat processing. Methodological work on audit sampling for multisource official statistics (Zhang, 2023), quality assurance frameworks (United Nations, 2019) and revision governance (Carson et al., 2004) treats documentation and reproducibility as governance requirements. The present results supply an empirical check of those requirements for one national yearbook."),
    ("### Implications for reporting and use", "Four reporting rules follow from the results. Any citation of a GUS accident count should state whether it refers to the registration year or the occurrence year: in 2024 the difference was 273 injured persons (0.41%) and 52 deaths (20.80%), and in 2023 it was 1,322 injured persons (1.93%) and 41 deaths (24.4%). Citations should also identify the release stage: the April preliminary release was later revised for deaths, serious injuries and the total rate, and several section and province rates changed by more than 1%, including Mazowieckie (3.53 to 2.83, −19.83%), which shows why citations should use the final release and why published revision explanations would help local prevention users. Rate comparisons should state the denominator definition and note that the annual denominator is not printed; the implied employment derived from the total rate and section and province rates agrees internally but is 1,038,893.3 persons below the GUS average in 2025, equivalent to 7.36% of the implied midpoint or 6.859% of the GUS average. Totals from remote work, private farms and self-employed compensations should not be added to the main total. For prevention practice, manufacturing, trade and human health accounted for most injuries, whereas construction, manufacturing and transportation accounted for most deaths; these distributions identify where inspection and prevention programmes can be targeted, and arithmetic closure of the audited tables means sector rankings can be used without adjustment for arithmetic discrepancies. Arithmetic closure does not establish epidemiological comparability because denominators, coverage exclusions and reporting routes remain."),
    ("### Prevention and policy use", "The boundaries carry direct consequences for prevention priority setting, programme evaluation and cross-country comparison. Using the preliminary total rate of 4.85 instead of the final 4.73 would overstate the 2025 rate by 2.54% of the final rate (0.12 per 1,000; 0.12/4.73), and citing occurrence-year rather than registration-year deaths for 2024 (198 against 250) would understate deaths by 20.80% (52 of 250). Programme evaluations that compare rates across years should use one release stage and state the denominator, and cross-country comparisons should match inclusion rules because section-level ESAW ratios ranged from 0.9569 to 0.9969 and level differences of up to 4.3% at section level require same-definition checks. These uses do not imply that any specific programme was effective; they define the data conditions under which such evaluations and comparisons can be made."),
    ("### Limitations", "This audit used aggregate published tables and did not access individual case records, working hours, occupation, exposure, firm characteristics or case-level registration dates. The 2025 yearbook is labelled final but may be revised in later editions, and only the 2024 and 2025 editions were compared at full table level. The denominator rule for rates is documented but the annual denominator values are not published, so implied employment is an accounting reconstruction that cannot be decomposed by exclusion category; the gap with GUS year-end employment is consistent with private-farm coverage but not uniquely attributable to it. Days lost per injured person is printed excluding persons injured in fatal accidents, so the indicator differs from days lost per all injured persons; the 2011 and 2012 values were not re-derived because the underlying non-fatal denominators are not verified. Section rates imply a 29.42% fall in agricultural implied employment between 2024 and 2025 while 18 other sections moved within ±2.56%; public documents do not allow the cause to be decomposed (denominator definition change or printed inconsistency), and a written query to GUS is outstanding. The 2011 headline rate appears as 8.34 in the 2011 report and 8.15 in the 2012 report while counts are identical; this is recorded as an unresolved printed difference, and the available documents do not resolve whether it reflects printing or calculation. The 2023 level-shift model is exploratory, rests on 16 annual points with three post-revision years, uses a normal approximation with HC1 standard errors, and does not identify a causal effect of the statistical card revision. Occurrence-year and registration-year differences cannot be decomposed because no adjustment table is published. ESAW and GUS differences cannot be attributed to one mechanism from public data. The frozen ESAW metadata did not state whether the transmitted counts refer to occurrence or registration year or how the national six-month death-recognition rule maps to the ESAW definition. Source differences in Figure 5 (0.5% against a recomputed 0.44%), in the daily average (183 against 182.8 or 182.1) and in the printed days-lost year-on-year index (98.0 against 97.65) were recorded as printed. The literature search covered OpenAlex, Crossref, PubMed and Europe PMC; Semantic Scholar, DBLP, CNKI, Scopus, Web of Science and Embase were not searched, and full texts of the closest Polish studies were not downloaded. In the databases searched, no prior yearbook reproducibility audit appeared in the Polish statistical literature records returned."),
    ("### Future directions", "Three extensions follow. Publication of annual denominator values, the days-lost denominator definition or of the excluded population would allow direct reproduction of published rates and decomposition of the gap with GUS employment totals. A public reconciliation table linking occurrence-year and registration-year counts and documenting preliminary-to-final revisions would reduce the risk of misreading the series. The procedure used here can be applied to later editions and to other national accident yearbooks that publish counts, rates and edition archives, allowing cross-country comparison of reproducibility practices. Case-level or linked administrative data would be needed to address under-reporting and the relation between recorded counts and injury burden, which the aggregate audit cannot estimate."),
]

CONCLUSIONS = "Poland's official work accident yearbooks for 2024–2025 closed arithmetically in all audited headline and subgroup tables, and published section and province rates were consistent with the national rate through implied employment inside its rounding interval. Four boundaries define responsible use of the statistics: occurrence-year and registration-year counts differed by up to 1,322 injuries and 52 deaths across 2022–2024; preliminary and final releases differed in deaths, serious injuries and the total rate; no count or share revisions were found in the nine headline fields across 14 adjacent edition pairs; and remote work, private farms and self-employed compensations remain separate universes. Annual denominator values are not printed, so the official denominator cannot be directly reproduced from public documents, and only implied employment can be reconstructed from published rates. For 2011, the total rate is printed as 8.34 in the 2011 report and 8.15 in the 2012 report while the counts agree (97,222 injured persons and 404 deaths), an unresolved printed difference."

AUTHOR_CONTRIBUTIONS = "The sole author contributed Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Visualization, Writing – review and editing, and Project administration."

AI_DECLARATION = "Generative artificial intelligence tools were used to assist with literature searching, drafting analysis code, drafting text and adversarial review in two review rounds. Round 1 used DeepSeek (deepseek-v4-pro and deepseek-flash through an automated research workflow), Zhipu GLM-5.3, ByteDance Seed-OSS-36B-Instruct and inclusionAI Ling-flash-2.0 (accessed through SiliconFlow), while an Alibaba Qwen3.6-35B-A3B call timed out. Round 2 used DeepSeek deepseek-v4-pro, Alibaba Qwen3.6-27B and inclusionAI Ling-flash-2.0, while Zhipu GLM-5.3 and Moonshot Kimi-K2.6 calls timed out. All numerical results were computed and verified against the frozen source documents by reproducible scripts. The author is responsible for the content and integrity of the manuscript."

DATA_AVAILABILITY = "All source documents are publicly available from Statistics Poland and Eurostat at the web addresses cited in the references. The 22 derived CSV panels, data dictionary, analysis and verification scripts, figure source data, verification outputs and supplementary tables are openly available in a public repository at __REPO_URL__. The Supplementary Material contains Tables S1–S7. No individual-level or restricted data were used."


TABLE1A_NOTE = "Note: Values are published counts or rates from the 2025 edition of Wypadki przy pracy (GUS, 2026a). Differences and percentage changes were recomputed from published values; a dash in the source tables is shown as zero for summation. The rate is per 1,000 employed persons and its denominator is the mean of year-end employment in the previous and current year. Days lost per injured person is printed by GUS excluding persons injured in fatal accidents. Percent changes use published 2024 values as the base."

TABLE2A_NOTE = "Note: Rates are per 1,000 employed persons as printed in the 2025 edition (GUS, 2026a). A dash in the source table is shown as 0; the source denotes non-occurrence. The Δ marker in source section labels indicates an abbreviated classification name, omitted here. Sections cover NACE Rev. 2 categories A to S. Shares do not sum to 100.0 because of rounding."

TABLE3_NOTE = "Note: Closure was tested with exact integer equality. For days-lost bands and the collective-accident identity, rows are the total row plus 19 NACE sections (20 rows); 20/20 rows closed means each row's bands sum to its own row total. For establishment size, age, seniority and ownership, 19/19 sections consistent means that within each of the 19 sections the category cells sum to that section's total. The collective-accident identity (accidents + injured persons in collective accidents − collective accidents = injured persons) held in 40 of 40 unit-year cells, which are 20 rows (total plus 19 sections) in two years. The four employment-status categories were indefinite contract (47,308), definite contract (17,002), other contract (2,031) and vocational training (251), summing to 66,592; the 141 difference from the 66,733 total reflects the 'of which employed' subset and is not a closure gap."


def build_body():
    lines = []
    lines.append("# Measuring Poland's official work accident statistics: a reproducibility and consistency audit of the 2024–2025 GUS yearbooks and the 2011–2024 editions")
    lines.append("")
    lines.append("## ABSTRACT")
    lines.append("")
    lines.append(ABSTRACT)
    lines.append("")
    lines.append(f"**Keywords:** {KEYWORDS}")
    lines.append("")
    lines.append("## INTRODUCTION")
    lines.append("")
    for _, p in INTRO:
        lines.append(p)
        lines.append("")
    lines.append("## MATERIALS AND METHODS")
    lines.append("")
    for h, p in METHODS:
        lines.append(h)
        lines.append("")
        lines.append(p)
        lines.append("")
    lines.append("## RESULTS")
    lines.append("")
    for h, p in RESULTS:
        lines.append(h)
        lines.append("")
        lines.append(p)
        lines.append("")
    lines.append("## DISCUSSION")
    lines.append("")
    for h, p in DISCUSSION:
        if h.startswith("p"):
            lines.append(p)
            lines.append("")
        else:
            lines.append(h)
            lines.append("")
            lines.append(p)
            lines.append("")
    lines.append("## CONCLUSIONS")
    lines.append("")
    lines.append(CONCLUSIONS)
    lines.append("")
    lines.append("## ACKNOWLEDGMENTS")
    lines.append("")
    lines.append("The author thanks Statistics Poland (Główny Urząd Statystyczny) and Eurostat for making the source tables publicly available.")
    lines.append("")
    lines.append("## DECLARATION OF INTEREST STATEMENT")
    lines.append("")
    lines.append("The author reports there are no competing interests to declare.")
    lines.append("")
    lines.append("## FUNDING")
    lines.append("")
    lines.append("No funding was obtained for this study.")
    lines.append("")
    lines.append("## AUTHOR CONTRIBUTIONS")
    lines.append("")
    lines.append(AUTHOR_CONTRIBUTIONS)
    lines.append("")
    lines.append("## DECLARATION OF GENERATIVE AI USE")
    lines.append("")
    lines.append(AI_DECLARATION)
    lines.append("")
    lines.append("## DATA AVAILABILITY STATEMENT")
    lines.append("")
    lines.append(DATA_AVAILABILITY)
    lines.append("")
    lines.append("## REFERENCES")
    lines.append("")
    for _, ref, _ in REFS:
        lines.append(ref)
        lines.append("")
    lines.append("## TABLES")
    lines.append("")
    lines.append("### Table 1. Headline indicators and release-stage revisions, Poland, 2024–2025")
    lines.append("")
    lines.append("### Table 1A. Headline indicators, 2024 and 2025")
    lines.append("")
    lines.append(table1a)
    lines.append("")
    lines.append(TABLE1A_NOTE)
    lines.append("")
    lines.append("### Table 1B. Preliminary (16 April 2026) and final (2025 report) values for selected indicators")
    lines.append("")
    lines.append(table1b)
    lines.append("")
    lines.append("Note: Preliminary values are from the 16 April 2026 GUS press release (GUS, 2026b); final values are from the 2025 annual report and tables (GUS, 2026a). Section rates are per 1,000 employed persons in the named section, and province rates are per 1,000 employed persons in the named province. Percentage changes in this table use the preliminary value as the base (for the total rate, -0.12/4.85 = -2.47%). Full 23-indicator comparison is in Supplementary Table S5.")
    lines.append("")
    lines.append("### Table 2. Work accidents by NACE section, 2024–2025")
    lines.append("")
    lines.append("### Table 2A. Injured persons, deaths, serious injuries and rate by NACE section, 2025")
    lines.append("")
    lines.append(table2a)
    lines.append("")
    lines.append(TABLE2A_NOTE)
    lines.append("")
    lines.append("### Table 2B. Section counts and rates, 2024 and 2025")
    lines.append("")
    lines.append(table2b)
    lines.append("")
    lines.append("Note: Counts are published injured persons and fatal injuries; rates are published total rates per 1,000 employed persons. Rate change is the 2025 rate minus the 2024 rate in published units.")
    lines.append("")
    lines.append("### Table 3. Internal closure and accounting-identity checks, 2024–2025")
    lines.append("")
    lines.append(table3)
    lines.append("")
    lines.append(TABLE3_NOTE)
    lines.append("")
    lines.append("### Table 4. Year basis and coverage boundaries")
    lines.append("")
    lines.append("### Table 4A. Occurrence-year and registration-year counts, 2022–2024")
    lines.append("")
    lines.append(table4a)
    lines.append("")
    lines.append("Note: Occurrence-year values are from Table 38 of the 2025 edition and Table 37 of the 2024 edition; registration-year values are from the main table of the corresponding edition. Differences are occurrence minus registration, with percentage differences in parentheses. The 2023 occurrence-row values are identical in both editions (nine of nine headline fields).")
    lines.append("")
    lines.append("### Table 4B. Coverage boundaries: remote work, private farms and self-employed compensations")
    lines.append("")
    lines.append(table4b)
    lines.append("")
    lines.append("Note: The main table, remote-work table and KRUS and ZUS tables use different coverage rules and units and are not additive. The main table excludes private farms and non-civilian personnel of defence and public security units. n.a. = not available in the compared edition.")
    lines.append("")
    lines.append("## FIGURE CAPTIONS")
    lines.append("")
    lines.append("Figure 1. Headline series and year-basis differences, Poland, 2010–2025. Panel A shows injured persons (left axis) and fatal injuries (right axis) for 2010–2025 from annual editions. Panel B shows the difference between occurrence-year and registration-year counts for injured persons (bars, left axis) and fatal injuries (markers, right axis) for 2022–2024. Data are from the 2025 edition tables and annual report (GUS, 2026a) and the 2024 edition (GUS, 2025).")
    lines.append("")
    lines.append("Figure 2. Section-level rates and external comparison, 2025 and 2024. Panel A shows published total rates per 1,000 employed persons by NACE section for 2025 in descending order. Panel B shows the ratio of Eurostat ESAW non-fatal counts to GUS non-fatal counts by NACE section for 2024 (range 0.9569 to 0.9969). Data are from the 2025 edition (GUS, 2026a) and Eurostat ESAW datasets hsw_n2_01 and hsw_n2_02 (Eurostat, 2026).")
    lines.append("")
    body = "\n".join(lines).replace("−", "-")
    body = body.replace("__REPO_URL__", REPO_URL)
    return body


def word_count_body(text):
    block = text.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
    body = " ".join(l for l in block.splitlines() if not l.startswith("#"))
    return len(body.split())


def main_build():
    body = build_body()
    out = S3 / "Manuscript_draft_v0.3_PL.md"
    out.write_text(body + "\n", encoding="utf-8")

    abstract = body.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
    kw = [k.strip() for k in KEYWORDS.split(";")]
    body_words = word_count_body(body)

    tp = f"""# Title Page - Not to Review

**Article type:** Original Article

**Title:** Measuring Poland's official work accident statistics: a reproducibility and consistency audit of the 2024–2025 GUS yearbooks and the 2011–2024 editions

**Author:** {AUTHOR}

**Affiliation:** School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China

**Corresponding author:** {AUTHOR}, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China. Email: {EMAIL}. ORCID: {ORCID}

**CRediT author statement:** {AUTHOR}: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Visualization, Writing – review and editing, Project administration.

**Keywords:** {KEYWORDS}

**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}

**Abstract word count:** {len(abstract.split())}

**Number of tables:** 4

**Number of figures:** 2

**Number of supplementary tables:** 7

**Funding:** No funding was obtained for this study.

**Competing interests:** The author reports there are no competing interests to declare.
"""
    tpp = S3 / "Title_Page_ICSP_v0.3_PL.md"
    tpp.write_text(tp, encoding="utf-8")

    meta = {
        "generated_at": "2026-12-31",
        "manuscript": out.name,
        "manuscript_bytes": out.stat().st_size,
        "manuscript_sha256": sha256(out),
        "title_page": tpp.name,
        "title_page_bytes": tpp.stat().st_size,
        "title_page_sha256": sha256(tpp),
        "abstract_words": len(abstract.split()),
        "body_words_intro_to_conclusion": body_words,
        "keyword_count": len(kw),
        "keywords": kw,
        "reference_count": len(REFS),
        "reference_order": [k for k, _, _ in REFS],
        "tables_numbered": 4,
        "figures_numbered": 2,
        "lines": len(body.splitlines()),
    }
    mp = S3 / "manuscript_pl_v03_build_meta.json"
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("abstract words", len(abstract.split()))
    print("body words", body_words)
    print("references", len(REFS))
    print("lines", len(body.splitlines()))
    print("bytes", out.stat().st_size, "sha256", meta["manuscript_sha256"])
    print("title page bytes", tpp.stat().st_size, "sha256", meta["title_page_sha256"])


if __name__ == "__main__":
    main_build()
