"""
excel_to_csv.py
Convert Dataset_2021-2025.xlsx into
  1) energy_data.csv        – one clean header row, English names, numeric values
  2) variable_log.csv       – one row per column: meaning, unit, frequency, missing %, range
Run:  python excel_to_csv.py
"""
import pandas as pd

# ---------------------------------------------------------------------------
# STEP 0 — settings
# ---------------------------------------------------------------------------
EXCEL_FILE = "Dataset 2021-2025.xlsx"   # change to your file name / path
DATA_CSV   = "energy_data.csv"
LOG_CSV    = "variable_log.csv"

# ---------------------------------------------------------------------------
# STEP 1 — read the sheet WITHOUT letting pandas guess the header
# The sheet has 3 header rows (merged cells), so we read everything as raw cells.
# ---------------------------------------------------------------------------
raw = pd.read_excel(EXCEL_FILE, sheet_name="Dataset", header=None)
print("Raw shape (rows, cols):", raw.shape)          # (1237, 101) = 3 header rows + 1234 days

# ---------------------------------------------------------------------------
# STEP 2 — rebuild the 3 header levels
# A merged cell in Excel is stored only in its FIRST column; the rest are blank (NaN).
# Forward-filling (ffill) copies the label to the right, undoing the merge.
# ---------------------------------------------------------------------------
group    = raw.iloc[0].ffill()                        # e.g. "TTF Futures Price"
subgroup = raw.iloc[1].groupby(group).ffill()         # e.g. "M+1" – filled only inside its own group
field    = raw.iloc[2]                                # e.g. "Open (€/MWh)"

# ---------------------------------------------------------------------------
# STEP 3 — translate the Italian words and fix typos in the headers
# ---------------------------------------------------------------------------
TRANSLATE = {
    "Supporto": "Support", "Resistenza": "Resistance",
    "Opzions": "Options", "Data": "Date",
    "edge founds": "hedge funds", "istitutions": "institutions",
    "Gemany": "Germany", "GWh/g": "GWh/d", "GWH/d": "GWh/d",
}
def clean_label(x):
    if pd.isna(x):
        return ""
    x = str(x).replace("\n", " ").strip()
    for it, en in TRANSLATE.items():
        x = x.replace(it, en)
    return x

group, subgroup, field = group.map(clean_label), subgroup.map(clean_label), field.map(clean_label)

# ---------------------------------------------------------------------------
# STEP 4 — short, code-friendly column names (same order as the Excel columns)
# ---------------------------------------------------------------------------
def ohlcv(p):  return [f"{p}_open", f"{p}_close", f"{p}_high", f"{p}_low", f"{p}_volume"]
def lsn(p):    return [f"{p}_long", f"{p}_short", f"{p}_net"]
COT_GROUPS = ["hedge_funds", "commercial", "commercial_risk_reducing",
              "investment_firms", "other_financial"]

names = (
    ["date"]
    + ohlcv("ttf_m1") + ohlcv("ttf_cal1")                  # gas futures
    + ohlcv("de_power_m1") + ohlcv("de_power_cal1")        # German power futures
    + ["psv_day_ahead", "ttf_day_ahead"]                   # spot gas
    + ["c2g_m1_support", "c2g_m1_resistance", "c2g_cal1_support", "c2g_cal1_resistance"]
    + [n for g in COT_GROUPS + ["total"] for n in lsn(f"cot_ttf_{g}")]
    + [n for g in COT_GROUPS + ["compliance", "total"] for n in lsn(f"cot_eua_{g}")]
    + ["ttf_option_premium", "ttf_implied_vol",
       "eua_dec", "coal_cal1", "brent_m1",
       "gas_cons_de", "gas_cons_de_avg2y", "gas_cons_fr", "gas_cons_fr_avg2y",
       "load_de", "load_fr", "ntc_import_fr", "ntc_import_scandi",
       "temp_de", "temp_fr", "temp_de_normal", "temp_fr_normal",
       "wind_de", "solar_de",
       "hydro_scandi", "hydro_alpine", "hydro_scandi_normal", "hydro_alpine_normal",
       "loadfactor_pv_de", "loadfactor_wind_de", "nuclear_fr",
       "norway_outages_actual", "norway_outages_sched_m1", "norway_import",
       "ukbl_interconnector", "russia_pipeline", "lng_sendout_eu",
       "eu_storage", "jkm_m1", "henry_hub"]
)
assert len(names) == raw.shape[1], f"{len(names)} names for {raw.shape[1]} columns"

# ---------------------------------------------------------------------------
# STEP 5 — build the clean data table
# ---------------------------------------------------------------------------
df = raw.iloc[3:].copy()                                  # drop the 3 header rows
df.columns = names
df["date"] = pd.to_datetime(df["date"])
df[names[1:]] = df[names[1:]].apply(pd.to_numeric, errors="coerce")   # text → numbers
df = df.reset_index(drop=True)

assert not df["date"].duplicated().any(), "duplicate dates found"
print("Clean shape:", df.shape, "|", df["date"].min().date(), "→", df["date"].max().date())

# ---------------------------------------------------------------------------
# STEP 6 — the variable log (data dictionary)
# Meaning + unit come from the column-name prefix; the rest is computed from the data.
# ---------------------------------------------------------------------------
MEANING = {  # prefix: (plain-English meaning, unit)
    "ttf_m1": ("Dutch TTF gas futures, front month (delivery next month)", "€/MWh"),
    "ttf_cal1": ("Dutch TTF gas futures, next calendar year", "€/MWh"),
    "de_power_m1": ("German baseload power futures, front month", "€/MWh"),
    "de_power_cal1": ("German baseload power futures, next calendar year", "€/MWh"),
    "psv_day_ahead": ("Italian PSV gas hub, day-ahead spot price", "€/MWh"),
    "ttf_day_ahead": ("TTF gas, day-ahead spot price", "€/MWh"),
    "c2g": ("Coal-to-gas switch level: TTF price at which coal and gas plants break even. "
            "Blank = TTF is outside the band", "€/MWh"),
    "cot_ttf": ("Commitments of Traders, TTF futures open positions (weekly, Wednesday)", "MWh"),
    "cot_eua": ("Commitments of Traders, EUA carbon futures open positions (weekly, Wednesday)", "tCO2"),
    "ttf_option_premium": ("TTF front-month option premium. Blank = option expired", "€/MWh"),
    "ttf_implied_vol": ("TTF front-month option implied volatility (0.05 = 5%)", "decimal"),
    "eua_dec": ("EU carbon allowance, following-December futures", "€/t"),
    "coal_cal1": ("API2 coal futures, next calendar year", "$/t"),
    "brent_m1": ("Brent crude oil, front month", "$/bbl"),
    "gas_cons": ("Daily gas consumption (published with 2-day delay)", "GWh/d"),
    "load": ("Actual electricity demand (published with 1-day delay)", "GW"),
    "ntc_import_fr": ("Max power import capacity France→Germany (scheduled week before)", "GW"),
    "ntc_import_scandi": ("Max power import capacity Norway+Sweden→Germany", "GW"),
    "temp": ("Average daily temperature", "°C"),
    "wind_de": ("Actual wind generation Germany", "GW"),
    "solar_de": ("Actual solar generation Germany", "GW"),
    "hydro": ("Hydro reservoir energy stored", "TWh"),
    "loadfactor": ("Renewable load factor = actual output / max possible (0.2 = 20%)", "decimal"),
    "nuclear_fr": ("Actual French nuclear generation", "GW"),
    "norway_outages_actual": ("Norwegian gas supply lost to maintenance, actual", "GWh/d"),
    "norway_outages_sched_m1": ("Norwegian gas maintenance scheduled for next month", "GWh/d"),
    "norway_import": ("Gas imports from Norway", "GWh/d"),
    "ukbl_interconnector": ("UK–Belgium gas flow (+ into Belgium, − into UK)", "GWh/d"),
    "russia_pipeline": ("Russian pipeline gas into Europe (transit ended 31-Dec-2024)", "GWh/d"),
    "lng_sendout_eu": ("Regasified LNG injected into European grid", "GWh/d"),
    "eu_storage": ("European gas storage level", "TWh"),
    "jkm_m1": ("JKM Asian LNG price, front month", "$/MMBtu"),
    "henry_hub": ("US Henry Hub gas price", "$/MMBtu"),
    "date": ("Trading date (business days)", ""),
}
TOKEN = {  # words in the rest of the column name → extra wording
    "open": "open", "close": "close (settlement)", "high": "daily high", "low": "daily low",
    "volume": "volume traded",
    "long": "long positions", "short": "short positions", "net": "net (long − short)",
    "support": "lower bound", "resistance": "upper bound",
    "avg2y": "avg of previous 2 years, same month", "normal": "seasonal normal",
    "de": "Germany", "fr": "France", "scandi": "Scandinavia", "alpine": "Alpine",
}
COT_WHO = {  # trader category inside COT column names
    "hedge_funds": "hedge funds", "commercial_risk_reducing": "commercial, risk-reducing only",
    "commercial": "commercial (utilities, producers)", "investment_firms": "investment firms & banks",
    "other_financial": "other financial institutions", "compliance": "operators with compliance obligation",
    "total": "all traders",
}

def describe(name):
    prefix = max((p for p in MEANING if name.startswith(p)), key=len)   # longest match wins
    text, unit = MEANING[prefix]
    rest = name[len(prefix):]                                            # e.g. "_hedge_funds_long"
    if prefix.startswith("cot"):
        who = next(v for k, v in COT_WHO.items() if k in rest)          # first (most specific) match
        text += f" – {who}"
    extras = [TOKEN[t] for t in rest.split("_") if t in TOKEN and TOKEN[t] not in text]
    if extras:
        text += " – " + ", ".join(extras)
    if name.endswith("_volume"):
        unit = "MWh"
    if "risk_reducing" in name:
        text += " [subset of 'commercial' – do NOT add to totals]"
    return text, unit

def frequency(s):
    """Guess how often a series really updates."""
    if s.notna().mean() < 0.3:
        return "weekly (blank on other days)"
    unchanged = (s.dropna().diff() == 0).mean()
    if unchanged > 0.5:
        return "weekly/monthly, forward-filled daily"
    return "daily"

rows = []
for i, col in enumerate(names):
    meaning, unit = describe(col)
    s = df[col]
    num = col != "date"
    rows.append({
        "column": col,
        "meaning": meaning,
        "unit": unit,
        "frequency": frequency(s) if num else "daily",
        "pct_missing": round(s.isna().mean() * 100, 1),
        "first_valid": df.loc[s.first_valid_index(), "date"].date(),
        "min": round(s.min(), 3) if num else "",
        "max": round(s.max(), 3) if num else "",
        "excel_column": i + 1,                       # 1 = column A
        "original_header": " | ".join(x for x in (group[i], subgroup[i], field[i]) if x),
    })
log = pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# STEP 7 — save
# utf-8-sig keeps "€" and "°C" readable when the CSV is opened in Excel
# ---------------------------------------------------------------------------
df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
log.to_csv(LOG_CSV, index=False, encoding="utf-8-sig")
print(f"Saved {DATA_CSV} and {LOG_CSV}")
print(log[["column", "unit", "frequency", "pct_missing"]].to_string(max_rows=15))
