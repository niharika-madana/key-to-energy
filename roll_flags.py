"""
roll_flags.py — flag days where a continuous futures series switches contract,
so the jump is not counted as a real return.
Run:  python roll_flags.py   (needs energy_data.csv in the same folder)
"""
import pandas as pd
import numpy as np

df = pd.read_csv("energy_data.csv", parse_dates=["date"], index_col="date")

# Fix from the issues log: TTF close in row t is day t-1's settlement -> move it back one day
df["ttf_m1_close"]   = df["ttf_m1_close"].shift(-1)
df["ttf_cal1_close"] = df["ttf_cal1_close"].shift(-1)

# ---------------------------------------------------------------------------
# 1. Calendar helpers: position of each trading day inside its month / year
# ---------------------------------------------------------------------------
d = df.index.to_series()
month = d.dt.to_period("M")
year = d.dt.year

first_td_month = d.groupby(month).transform("min") == d      # first trading day of month
last_td_month  = d.groupby(month).transform("max") == d      # last trading day of month
last_td_year   = (d.groupby(year).transform("max") == d) & (d.dt.month == 12)   # last trading day of December

# JKM rolls mid-month: first trading day on or after the 16th
after15 = d[d.dt.day >= 16]                                          # trading days from the 16th on
jkm_dates = after15.groupby(after15.dt.to_period("M")).min()         # first such day in each month
jkm_roll = d.isin(jkm_dates)

# EUA Dec contract expires on the last Monday of December -> roll on the next trading day
last_monday_dec = d[(d.dt.month == 12) & (d.dt.dayofweek == 0)].groupby(year).transform("max")
eua_roll = pd.Series(False, index=df.index)
for y, lm in last_monday_dec.groupby(last_monday_dec.dt.year).first().items():
    nxt = d[d > lm]
    if len(nxt):
        eua_roll[nxt.iloc[0]] = True

# ---------------------------------------------------------------------------
# 2. One flag column per series (rules chosen from where the jumps actually are)
# ---------------------------------------------------------------------------
flags = pd.DataFrame({
    "roll_de_power_m1":   last_td_month,                                  # biggest jumps: last trading day
    "roll_ttf_m1":        first_td_month,                                 # modest jump on first trading day
    "roll_de_power_cal1": last_td_year,
    "roll_ttf_cal1":      last_td_year,
    "roll_eua_dec":       eua_roll,
    "roll_jkm_m1":        jkm_roll,
}, index=df.index)

print("Days flagged per series:")
print(flags.sum().to_string())

# ---------------------------------------------------------------------------
# 3. How to USE the flags
# ---------------------------------------------------------------------------
series = {"de_power_m1_close": "roll_de_power_m1", "ttf_m1_close": "roll_ttf_m1",
          "de_power_cal1_close": "roll_de_power_cal1", "ttf_cal1_close": "roll_ttf_cal1",
          "eua_dec": "roll_eua_dec", "jkm_m1": "roll_jkm_m1"}

# (a) Daily returns: set the return ON a roll day to NaN
ret = np.log(df[list(series)]).diff()
ret_clean = ret.copy()
for col, flag in series.items():
    ret_clean.loc[flags[flag], col] = np.nan

# (b) Forward h-day targets (D+1, D+3, D+5): KEEP every row (KtE scores the raw series),
#     but add a feature saying whether a roll falls inside the window (t, t+h].
#     Roll dates are known in advance, so this feature is legal to use at time t.
def roll_in_window(roll_flag, h):
    return (sum(roll_flag.shift(-k, fill_value=False).astype(int) for k in range(1, h + 1)) > 0).astype(int)

targets = {}
for col in ["de_power_m1_close", "ttf_m1_close", "eua_dec"]:
    name = col.replace("_close", "")
    for h in (1, 3, 5):
        targets[f"y_{name}_d{h}"] = np.log(df[col].shift(-h) / df[col])          # target: return t -> t+h
        targets[f"x_roll_{name}_d{h}"] = roll_in_window(flags[series[col]], h)  # feature: roll ahead?
targets = pd.DataFrame(targets)

# Does the roll feature carry information? mean target return with vs without a roll in the window
for col in ["de_power_m1_close", "ttf_m1_close"]:
    name = col.replace("_close", "")
    y, x = targets[f"y_{name}_d1"], targets[f"x_roll_{name}_d1"]
    print(f"{name} D+1 mean |return|: roll in window {y[x==1].abs().mean():.4f} vs none {y[x==0].abs().mean():.4f}")

# ---------------------------------------------------------------------------
# 4. Check it worked: big jumps should disappear, fat tails should shrink
# ---------------------------------------------------------------------------
check = pd.DataFrame({
    "max_abs_ret_before": ret.abs().max(),
    "max_abs_ret_after":  ret_clean.abs().max(),
    "kurtosis_before":    ret.kurt(),
    "kurtosis_after":     ret_clean.kurt(),
}).round(3)
print("\nEffect of removing roll days:\n", check.to_string())
print("\nTarget rows available:", targets.filter(like="y_").notna().sum().min(), "-", targets.filter(like="y_").notna().sum().max(), "of", len(df))

# ---------------------------------------------------------------------------
# 5. Save
# ---------------------------------------------------------------------------
pd.concat([df, flags.astype(int), targets], axis=1).to_csv("energy_with_rolls.csv", encoding="utf-8-sig")
print("\nSaved energy_with_rolls.csv")
