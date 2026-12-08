"""
compare_runs.py — previous run (old KtE data + our TTF shift) vs re-run (KtE corrected data, kte_raw).
Usage: python compare_runs.py <baseline_dir> <new_dir> <out_csv_prefix>
"""
import sys
import numpy as np
import pandas as pd

B, N, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)
K = ["target", "h", "model"]

# ---- 1. All 171 model runs: Theil's U old vs new -----------------------------------------
a_old = pd.read_csv(f"{B}/all_models_2025.csv")
a_new = pd.read_csv(f"{N}/all_models_2025.csv")
m = a_old[K + ["Theil_U", "p_vs_RW"]].merge(a_new[K + ["Theil_U", "p_vs_RW"]], on=K, suffixes=("_old", "_new"), how="outer")
m["dU"] = m.Theil_U_new - m.Theil_U_old
m.to_csv(f"{OUT}_all_models_old_vs_new.csv", index=False)
print(f"Runs: old {len(a_old)}, new {len(a_new)}, matched {m.dropna(subset=['Theil_U_old','Theil_U_new']).shape[0]}")
print("\nTheil's U change by target (new - old), median and max |change| across all runs:")
print(m.groupby(["target", "h"]).dU.agg(median="median", max_abs=lambda s: s.abs().max()).round(4).to_string())
for lbl, df in [("old", a_old), ("new", a_new)]:
    n_beat = (df.Theil_U < 1).sum(); n_sig = ((df.Theil_U < 1) & (df.p_vs_RW < .05)).sum()
    print(f"{lbl}: runs with U<1: {n_beat} of {len(df)}; U<1 and p<0.05: {n_sig}")

# ---- 2. The 9 recommended models (same pre-registered rule as before) -------------------
REC = {("de_power_m1", 1): "AR(1) direct [BIC]", ("de_power_m1", 3): "AR(1) iter_zero", ("de_power_m1", 5): "AR(1) iter_zero",
       ("ttf_m1", 1): None, ("ttf_m1", 3): "AR(1) iter_zero", ("ttf_m1", 5): "AR(1) iter_zero",
       ("eua_dec", 1): None, ("eua_dec", 3): None, ("eua_dec", 5): None}
rows = []
for (t, h), mod in REC.items():
    # AR(1) is the recommendation family for every target; random-walk targets show what AR(1) would have scored
    look = mod or ("AR(1) iter_zero" if h > 1 else "AR(1) direct [BIC]")
    for lbl, df in [("old", a_old), ("new", a_new)]:
        r = df[(df.target == t) & (df.h == h) & (df.model == look)]
        if len(r):
            rows.append({"target": t, "h": h, "model": look, "run": lbl, "Theil_U": r.Theil_U.iloc[0], "p_vs_RW": r.p_vs_RW.iloc[0],
                         "recommended_before": mod or "Random walk"})
R = pd.DataFrame(rows).pivot_table(index=["target", "h", "model", "recommended_before"], columns="run", values=["Theil_U", "p_vs_RW"]).round(4)
R.columns = [f"{a}_{b}" for a, b in R.columns]
R = R.reset_index()
R["now_beats_RW"] = R.Theil_U_new < 1
R["now_significant"] = (R.Theil_U_new < 1) & (R.p_vs_RW_new < .05)
R.to_csv(f"{OUT}_recommended_old_vs_new.csv", index=False)
print("\nAR(1) family (the recommendation) on each target, old vs new:")
print(R.to_string(index=False))

# ---- 3. Best model per target, for reference only (test-selected = snooping) -------------
print("\nBest 2025 Theil's U per target (reference only):")
for lbl, df in [("old", a_old), ("new", a_new)]:
    b = df.sort_values("Theil_U").groupby(["target", "h"]).head(1).sort_values(["target", "h"])
    print(lbl, "; ".join(f"{t} D+{h}: {mod} {u:.3f}" for t, h, mod, u in b[["target", "h", "model", "Theil_U"]].itertuples(index=False)))

# ---- 4. Driver scorecard, D+1: which drivers pass the rule, old vs new --------------------
def passing(path):
    s = pd.read_csv(path)
    s = s[s.target.str.endswith("_d1") & s.sign_stable & s.significant_post]
    return {t: set(g.feature) for t, g in s.groupby("target")}
po, pn = passing(f"{B}/driver_scorecard.csv"), passing(f"{N}/driver_scorecard.csv")
print("\nD+1 drivers passing the scorecard rule (same sign both regimes, significant post-crisis):")
for t in sorted(set(po) | set(pn)):
    o, n = po.get(t, set()), pn.get(t, set())
    print(f"  {t}: kept {sorted(o & n)} | new {sorted(n - o)} | dropped {sorted(o - n)}")
sco = pd.read_csv(f"{B}/driver_scorecard.csv"); scn = pd.read_csv(f"{N}/driver_scorecard.csv")
j = sco.merge(scn, on=["target", "feature"], suffixes=("_old", "_new"))
j["d_rho_post"] = j.rho_post_new - j.rho_post_old
big = j.loc[j.d_rho_post.abs().sort_values(ascending=False).index].head(10)
print("\nLargest changes in post-crisis correlation:")
print(big[["target", "feature", "rho_post_old", "rho_post_new", "d_rho_post"]].round(3).to_string(index=False))
j.to_csv(f"{OUT}_scorecard_old_vs_new.csv", index=False)

# ---- 5. ARX diagnostics: drivers chosen and VIF ------------------------------------------
do = pd.read_csv(f"{B}/arx_all_diagnostics.csv"); dn = pd.read_csv(f"{N}/arx_all_diagnostics.csv")
cols = ["target", "h", "U_ARX_vs_RW", "drivers_joint_p", "max_VIF", "MZ_slope"]
d = do[cols].merge(dn[cols], on=["target", "h"], suffixes=("_old", "_new"))
print("\nARX(1): Theil's U, joint driver p, max VIF, Mincer-Zarnowitz slope — old vs new:")
print(d.round(3).to_string(index=False))
