import pandas as pd, numpy as np
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
df = pd.read_csv("energy_data.csv", parse_dates=["date"], index_col="date")
H = lambda t: print(f"\n=== {t} ===")

H("1. OHLC consistency (high>=open,close ; low<=open,close)")
for p in ["ttf_m1", "ttf_cal1", "de_power_m1", "de_power_cal1"]:
    o, c, h, l = (df[f"{p}_{x}"] for x in ["open", "close", "high", "low"])
    bad_h = h < np.maximum(o, c) - 1e-9; bad_l = l > np.minimum(o, c) + 1e-9
    print(f"{p:14s} high<max(o,c): {bad_h.sum():3d} | low>min(o,c): {bad_l.sum():3d} | high<low: {(h<l).sum()}")
    if bad_h.sum() + bad_l.sum():
        ex = df.loc[bad_h | bad_l, [f"{p}_{x}" for x in ["open","high","low","close"]]]
        print("   e.g.", ex.head(3).round(2).to_dict("index"))

H("2. Stale prices (close identical to previous day)")
prices = ["ttf_m1_close","ttf_cal1_close","de_power_m1_close","de_power_cal1_close","ttf_day_ahead",
          "psv_day_ahead","eua_dec","coal_cal1","brent_m1","jkm_m1","henry_hub"]
for c in prices:
    same = (df[c].diff() == 0)
    runs = same.groupby((~same).cumsum()).sum().max()
    print(f"{c:22s} repeats: {same.sum():3d}  longest run: {runs}")

H("3. Big daily moves (|log ret| > 25%)")
for c in prices:
    r = np.log(df[c]).diff()
    big = r[r.abs() > .25]
    if len(big): print(c, {d.date(): round(v, 2) for d, v in big.items()})

H("4. Cross-market consistency")
s = df.ttf_day_ahead - df.ttf_m1_close
print("TTF DA − M+1: median", s.median().round(2), "| extremes:", s.nsmallest(2).round(1).to_dict(), s.nlargest(2).round(1).to_dict())
s = df.psv_day_ahead - df.ttf_day_ahead
print("PSV − TTF DA: median", s.median().round(2), "| days PSV<TTF−5:", (s < -5).sum(), s.nsmallest(3).round(1).to_dict())

H("5. Accounting identities (COT)")
for m, groups in [("ttf", ["hedge_funds","commercial","investment_firms","other_financial"]),
                  ("eua", ["hedge_funds","commercial","investment_firms","other_financial","compliance"])]:
    d = df.dropna(subset=[f"cot_{m}_total_long"])
    netbad = sum(((d[f"cot_{m}_{g}_long"]-d[f"cot_{m}_{g}_short"]-d[f"cot_{m}_{g}_net"]).abs() > 1).sum() for g in groups+["total"])
    tot = sum(d[f"cot_{m}_{g}_long"] for g in groups)
    print(f"COT {m}: net≠long−short cells: {netbad} | sum(groups)/total long: {(tot/d[f'cot_{m}_total_long']).agg(['min','max']).round(4).tolist()}")
    print(f"   long total vs short total (should be ~equal, every long has a short): ratio range",
          (d[f"cot_{m}_total_long"]/d[f"cot_{m}_total_short"]).agg(['min','median','max']).round(3).tolist())
    wk = d.index.to_series().diff().dt.days
    print(f"   COT gaps >7 days: {wk[wk>7].index.date.tolist()}")

H("6. Physical bounds & implied capacities")
cap_w = df.wind_de / df.loadfactor_wind_de; cap_s = df.solar_de / df.loadfactor_pv_de
print("Implied wind capacity GW (gen/LF) by year:", cap_w.groupby(df.index.year).median().round(1).to_dict())
print("Implied solar capacity GW by year:", cap_s.groupby(df.index.year).median().round(1).to_dict())
print("LF wind > 0.6:", (df.loadfactor_wind_de > .6).sum(), "| wind_de > 45 GW:", df.wind_de[df.wind_de>45].round(1).to_dict())
print("Solar by month (GW):", df.solar_de.groupby(df.index.month).mean().round(1).to_dict())
for c, lo, hi in [("load_de",35,80),("load_fr",30,95),("nuclear_fr",15,63),("temp_de",-20,35),("eu_storage",0,1150)]:
    out = df[c][(df[c]<lo)|(df[c]>hi)]
    print(f"{c:11s} outside [{lo},{hi}]: {out.round(1).to_dict()}")
ds = df.eu_storage.diff()
print("EU storage daily change > 15 TWh:", ds[ds.abs()>15].round(1).to_dict())
print("Temp anomaly DE |actual−normal|>15°C:", (df.temp_de-df.temp_de_normal)[lambda x: x.abs()>15].round(1).to_dict())

H("7. Units / scale")
print("implied vol range:", df.ttf_implied_vol.agg(['min','median','max']).round(3).tolist(), "(decimal → ×100 for %)")
print("gas_cons_de / avg2y range:", (df.gas_cons_de/df.gas_cons_de_avg2y).agg(['min','median','max']).round(2).tolist())
print("c2g support > resistance:", (df.c2g_m1_support > df.c2g_m1_resistance).sum(), (df.c2g_cal1_support > df.c2g_cal1_resistance).sum())
print("Option premium when vol missing / vice versa:", (df.ttf_option_premium.notna() ^ df.ttf_implied_vol.notna()).sum())
print("Norway outages > 0 share:", (df.norway_outages_actual>0).mean().round(2), "| sched_m1 min:", df.norway_outages_sched_m1.min())

H("8. Duplicated / near-identical columns")
num = df.select_dtypes("number")
a = num.corr().abs().to_numpy(copy=True); np.fill_diagonal(a, 0); c = pd.DataFrame(a, index=num.columns, columns=num.columns)
pairs = c.stack()[lambda x: x > .995].reset_index()
pairs = pairs[pairs.level_0 < pairs.level_1]
print(pairs[~pairs.level_0.str.split("_").str[:2].eq(pairs.level_1.str.split("_").str[:2])].to_string() or "none across blocks")
for a, b in [("hydro_scandi","hydro_scandi_normal"),("hydro_alpine","hydro_alpine_normal"),("temp_de","temp_de_normal")]:
    print(f"{a} == {b} on {(df[a]==df[b]).sum()} days")

H("9. Timing alignment: same-day vs lagged correlations")
def best_lag(x, y, lags=range(-3, 4)):
    return {L: round(x.corr(y.shift(L)), 3) for L in lags}
print("temp_de vs load_de (levels, deseasoned by month):")
dm = lambda s: s - s.groupby(df.index.month).transform("mean")
print("  ", best_lag(dm(df.load_de), dm(df.temp_de)))
print("TTF DA return vs TTF M+1 return:", best_lag(np.log(df.ttf_day_ahead).diff(), np.log(df.ttf_m1_close).diff()))
print("JKM return vs TTF M+1 return:", best_lag(np.log(df.ttf_m1_close).diff(), np.log(df.jkm_m1).diff()))
print("Henry Hub return vs TTF M+1 return:", best_lag(np.log(df.ttf_m1_close).diff(), np.log(df.henry_hub).diff()))
print("Brent return vs TTF M+1 return:", best_lag(np.log(df.ttf_m1_close).diff(), np.log(df.brent_m1).diff()))

H("10. Step-updated series: on which weekdays do they change?")
for col in ["hydro_scandi","hydro_alpine","ntc_import_fr","ntc_import_scandi"]:
    ch = df[col].diff().fillna(0) != 0
    print(f"{col:18s}", df.index[ch].day_name().value_counts().to_dict())
d = df["hydro_scandi"]; ch = d.diff()
print("Example week hydro_scandi:\n", d["2023-03-01":"2023-03-15"].round(2).to_string())

H("11. Contract rolls (M+1 month-end, Cal+1 year-end, EUA December)")
r = np.log(df.ttf_m1_close).diff()
me = df.index.to_series().dt.month.diff().fillna(0) != 0
print("TTF M+1 |ret| first day of month vs other days:", r[me].abs().mean().round(4), "vs", r[~me].abs().mean().round(4))
r2 = np.log(df.de_power_m1_close).diff()
print("DE power M+1 |ret| first day of month vs other:", r2[me].abs().mean().round(4), "vs", r2[~me].abs().mean().round(4))
ye = df.index.to_series().dt.year.diff().fillna(0) != 0
for c in ["ttf_cal1_close","de_power_cal1_close","eua_dec"]:
    rr = np.log(df[c]).diff()
    print(f"{c}: first trading day of year returns", {d.date(): round(v,3) for d, v in rr[ye].items()})
re = np.log(df.eua_dec).diff()
dec = re[(re.index.month == 12) & (re.index.day >= 10) & (re.index.day <= 22)]
print("EUA biggest moves mid-December:", {d.date(): round(v,3) for d, v in dec.abs().nlargest(5).items()})

H("12. TTF close timing test (is row t's close really day t's settlement?)")
for p in ["ttf_m1", "ttf_cal1", "de_power_m1", "de_power_cal1"]:
    c, h, l = df[f"{p}_close"], df[f"{p}_high"], df[f"{p}_low"]
    inside = lambda k: ((c.shift(k) <= h + 1e-9) & (c.shift(k) >= l - 1e-9)).mean().round(3)
    print(f"{p:14s} close inside same-day high/low: as given {inside(0)} | if shifted back one day {inside(-1)}")
fix = np.log(df.ttf_m1_close.shift(-1)).diff(); pw = np.log(df.de_power_m1_close).diff()
print("TTF vs DE power same-day return corr: as given", round(np.log(df.ttf_m1_close).diff().corr(pw), 3), "| shifted", round(fix.corr(pw), 3))
