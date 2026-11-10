"""
compile_results.py — combine the 2025 test results of all three notebooks into one table (all_models_2025.csv).
Run after the three notebooks, in the same folder:
    KtE_EDA_and_models.ipynb             -> results_test_2025.csv   (54 runs)
    KtE_ARX_model_diagnostics.ipynb      -> arx_all_diagnostics.csv  (9 runs)
    KtE_AR_lag_grid_and_iterated.ipynb   -> ar_lag_grid.csv (90 runs) + iterated_vs_direct.csv (18 iterated runs)
The random walk is the benchmark, not a run, so it is excluded.
"""
import pandas as pd

# Notebook 1: historical mean, AR, Lasso, driver regression, gradient boosting (2 variants) x 9 targets
nb1 = pd.read_csv("results_test_2025.csv")[["target", "h", "model", "Theil_U", "dir_acc_%", "DM_p_vs_RW"]]
nb1 = nb1[nb1.model != "random_walk"].rename(columns={"DM_p_vs_RW": "p_vs_RW"})
nb1["source"], nb1["test"] = "NB1", "DM"

# Notebook 2: ARX(1) direct x 9 targets
nb2 = pd.read_csv("arx_all_diagnostics.csv")[["target", "h", "U_ARX_vs_RW", "dir_acc_%", "DM_p_vs_RW"]]
nb2 = nb2.rename(columns={"U_ARX_vs_RW": "Theil_U", "DM_p_vs_RW": "p_vs_RW"})
nb2["model"], nb2["source"], nb2["test"] = "ARX(1) direct", "NB2", "DM"

# Notebook 3a: AR(p) and ARX(p), p = 1..5, x 9 targets (90 runs)
grid = pd.read_csv("ar_lag_grid.csv")
grid["model"] = grid.family + "(" + grid.p.astype(str) + ") direct" + grid.BIC_choice.map({True: " [BIC]", False: ""})
grid = grid.rename(columns={"CW_p_vs_RW": "p_vs_RW"})[["target", "h", "model", "Theil_U", "p_vs_RW", "R2_oos_%"]]
grid["source"], grid["test"] = "NB3", "CW"

# Notebook 3b: iterated forecasts for D+3 and D+5 (direct rows already in the grid)
it = pd.read_csv("iterated_vs_direct.csv")
it = it[it.method != "direct"].copy()
it["model"] = it.family + "(1) " + it.method
it = it.rename(columns={"CW_p_vs_RW": "p_vs_RW"})[["target", "h", "model", "Theil_U", "p_vs_RW", "R2_oos_%", "DM_p_vs_direct"]]
it["source"], it["test"] = "NB3", "CW"

ALL = pd.concat([nb1, nb2, grid, it], ignore_index=True)
ALL.to_csv("all_models_2025.csv", index=False)

print(f"{len(ALL)} model runs")
print(ALL.groupby("source").size().to_string())
print("\nBest Theil's U per target (reference only: picking by test score is data snooping):")
print(ALL.sort_values("Theil_U").groupby(["target", "h"]).head(1)[["target", "h", "model", "Theil_U", "p_vs_RW"]]
      .sort_values(["target", "h"]).round(3).to_string(index=False))
