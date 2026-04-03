"""
tennis_analysis.py
==================
Statistical analysis of what drives match wins in ATP hard court tennis.
Produces a multi-page PDF report with charts saved to the output folder.
"""

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import seaborn as sns
from scipy import stats
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
CSV_PATH = "match_data/enriched_combined_data.csv"
OUT_DIR  = Path("plots")
OUT_DIR.mkdir(exist_ok=True)

# ── Palette / style ───────────────────────────────────────────────────────────
BG       = "#0d1117"
PANEL    = "#161b22"
GRID     = "#21262d"
WINNER   = "#3fb950"   # green
LOSER    = "#f85149"   # red
ACCENT   = "#58a6ff"   # blue
TEXT     = "#e6edf3"
SUBTEXT  = "#8b949e"
DIVIDER  = "#30363d"

plt.rcParams.update({
    "figure.facecolor":  BG,
    "axes.facecolor":    PANEL,
    "axes.edgecolor":    GRID,
    "axes.labelcolor":   TEXT,
    "axes.titlecolor":   TEXT,
    "xtick.color":       SUBTEXT,
    "ytick.color":       SUBTEXT,
    "grid.color":        GRID,
    "grid.linewidth":    0.6,
    "text.color":        TEXT,
    "font.family":       "monospace",
    "figure.dpi":        150,
    "axes.spines.top":   False,
    "axes.spines.right": False,
})

# ── Load & engineer features ──────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)
n  = len(df)
print(f"Loaded {n} matches")

# Derived percentages
df["w_1stSrvPct"]  = df["w_1stIn"]  / df["w_svpt"]
df["l_1stSrvPct"]  = df["l_1stIn"]  / df["l_svpt"]
df["w_1stWonPct"]  = df["w_1stWon"] / df["w_1stIn"].replace(0, np.nan)
df["l_1stWonPct"]  = df["l_1stWon"] / df["l_1stIn"].replace(0, np.nan)
df["w_2ndWonPct"]  = df["w_2ndWon"] / (df["w_svpt"] - df["w_1stIn"]).replace(0, np.nan)
df["l_2ndWonPct"]  = df["l_2ndWon"] / (df["l_svpt"] - df["l_1stIn"]).replace(0, np.nan)
df["w_bpConvPct"]  = df["w_bpConv"] / df["w_bpConvFaced"].replace(0, np.nan)
df["l_bpConvPct"]  = df["l_bpConv"] / df["l_bpConvFaced"].replace(0, np.nan)
total_games        = df["w_SvGms"] + df["l_SvGms"]
df["w_uePerGame"]  = df["w_ue"] / total_games
df["l_uePerGame"]  = df["l_ue"] / total_games

# Differentials (winner minus loser — positive = winner advantage)
diff_map = {
    "1st Srv %":        ("w_1stSrvPct",  "l_1stSrvPct"),
    "1st Srv Pts Won %":("w_1stWonPct",  "l_1stWonPct"),
    "2nd Srv Pts Won %":("w_2ndWonPct",  "l_2ndWonPct"),
    "Unforced Errors":  ("w_ue",         "l_ue"),
    "UE per Game":      ("w_uePerGame",  "l_uePerGame"),
    "Winners":          ("w_winners",    "l_winners"),
    "BP Conv %":        ("w_bpConvPct",  "l_bpConvPct"),
    "Svc Pts Won":      ("w_svcPtsWon",  "l_svcPtsWon"),
    "Ret Pts Won":      ("w_retPtsWon",  "l_retPtsWon"),
    "1st Srv Speed":    ("w_1stSrvSpeed","l_1stSrvSpeed"),
    "2nd Srv Speed":    ("w_2ndSrvSpeed","l_2ndSrvSpeed"),
    "Aces":             ("w_ace",        "l_ace"),
    "Double Faults":    ("w_df",         "l_df"),
    "Net Pts Won":      ("w_netPtsWon",  "l_netPtsWon"),
    "Return Rating":    ("w_returnRating","l_returnRating"),
    "Serve Rating":     ("w_serveRating", "l_serveRating"),
}
for label, (wc, lc) in diff_map.items():
    key = "diff_" + label.replace(" ", "_").replace("%", "pct")
    if wc in df.columns and lc in df.columns:
        df[key] = df[wc] - df[lc]

# ── Helper: tidy axis ─────────────────────────────────────────────────────────
def tidy(ax, title="", xlabel="", ylabel="", grid=True):
    if title:
        ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9)
    if grid:
        ax.grid(axis="y", alpha=0.4)
    ax.tick_params(labelsize=8)

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 1 — Winner vs Loser stat comparison (violin + mean bars)
# ═══════════════════════════════════════════════════════════════════════════════
compare_stats = [
    ("1st Serve %",          "w_1stSrvPct",  "l_1stSrvPct",  True),
    ("1st Srv Pts Won %",    "w_1stWonPct",  "l_1stWonPct",  True),
    ("2nd Srv Pts Won %",    "w_2ndWonPct",  "l_2ndWonPct",  True),
    ("Break Pt Conv %",      "w_bpConvPct",  "l_bpConvPct",  True),
    ("Unforced Errors",      "w_ue",         "l_ue",         False),
    ("UE per Game",          "w_uePerGame",  "l_uePerGame",  False),
    ("Winners",              "w_winners",    "l_winners",    False),
    ("Return Pts Won",       "w_retPtsWon",  "l_retPtsWon",  False),
    ("Aces",                 "w_ace",        "l_ace",        False),
    ("Double Faults",        "w_df",         "l_df",         False),
    ("1st Serve Speed",      "w_1stSrvSpeed","l_1stSrvSpeed",False),
    ("Serve Rating",         "w_serveRating","l_serveRating",False),
]

fig1, axes = plt.subplots(3, 4, figsize=(20, 13))
fig1.patch.set_facecolor(BG)
fig1.suptitle("Winner vs Loser — Key Stat Distributions", fontsize=15,
              fontweight="bold", color=TEXT, y=0.98)

for ax, (title, wc, lc, is_pct) in zip(axes.flat, compare_stats):
    w_vals = df[wc].dropna()
    l_vals = df[lc].dropna()
    if is_pct:
        w_vals = w_vals * 100
        l_vals = l_vals * 100

    parts_w = ax.violinplot([w_vals], positions=[0], widths=0.7,
                             showmedians=False, showextrema=False)
    parts_l = ax.violinplot([l_vals], positions=[1], widths=0.7,
                             showmedians=False, showextrema=False)

    for pc in parts_w["bodies"]:
        pc.set_facecolor(WINNER); pc.set_alpha(0.5); pc.set_edgecolor(WINNER)
    for pc in parts_l["bodies"]:
        pc.set_facecolor(LOSER);  pc.set_alpha(0.5); pc.set_edgecolor(LOSER)

    # Mean lines
    ax.hlines(w_vals.mean(), -0.35, 0.35, colors=WINNER, lw=2.5, zorder=5)
    ax.hlines(l_vals.mean(), 0.65,  1.35, colors=LOSER,  lw=2.5, zorder=5)

    # Mean labels
    fmt = "{:.1f}%" if is_pct else "{:.1f}"
    ax.text(0,   w_vals.mean(), f" {fmt.format(w_vals.mean())}", color=WINNER,
            va="center", fontsize=7.5, fontweight="bold")
    ax.text(1.0, l_vals.mean(), f" {fmt.format(l_vals.mean())}", color=LOSER,
            va="center", fontsize=7.5, fontweight="bold")

    # t-test p value
    t, p = stats.ttest_ind(w_vals.dropna(), l_vals.dropna())
    sig = "***" if p < 0.001 else ("**" if p < 0.01 else ("*" if p < 0.05 else "ns"))
    ax.text(0.5, 0.97, sig, transform=ax.transAxes, ha="center", va="top",
            fontsize=10, color=ACCENT, fontweight="bold")

    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Winner", "Loser"], fontsize=8)
    tidy(ax, title=title)

plt.tight_layout(rect=[0, 0, 1, 0.97])
fig1.savefig(OUT_DIR / "fig1_winner_loser_distributions.png", bbox_inches="tight",
             facecolor=BG)
plt.close(fig1)
print("Fig 1 done")

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 2 — Correlation heatmap: stat differentials vs implied win margin
# ═══════════════════════════════════════════════════════════════════════════════

# Build a player-perspective frame: each row = one player's stats + outcome (1=won, 0=lost)
winner_rows = df.copy()
winner_rows["won"] = 1
winner_rows = winner_rows.rename(columns={c: c.replace("w_","p_").replace("l_","opp_")
                                          for c in winner_rows.columns})

loser_rows = df.copy()
loser_rows["won"] = 0
# Swap w_ and l_ for loser perspective
loser_rename = {}
for c in loser_rows.columns:
    if c.startswith("w_"):
        loser_rename[c] = "p_" + c[2:]
    elif c.startswith("l_"):
        loser_rename[c] = "opp_" + c[2:]
loser_rows = loser_rows.rename(columns=loser_rename)

player_df = pd.concat([winner_rows, loser_rows], ignore_index=True)

# Player-level percentage stats
player_df["p_1stSrvPct"]  = player_df["p_1stIn"]  / player_df["p_svpt"]
player_df["p_1stWonPct"]  = player_df["p_1stWon"]  / player_df["p_1stIn"].replace(0, np.nan)
player_df["p_2ndWonPct"]  = player_df["p_2ndWon"]  / (player_df["p_svpt"] - player_df["p_1stIn"]).replace(0, np.nan)
player_df["p_bpConvPct"]  = player_df["p_bpConv"]  / player_df["p_bpConvFaced"].replace(0, np.nan)
total_g = player_df["p_SvGms"] + player_df["opp_SvGms"]
player_df["p_uePerGame"]  = player_df["p_ue"] / total_g

heatmap_stats = {
    "1st Srv %":          "p_1stSrvPct",
    "1st Srv Pts Won %":  "p_1stWonPct",
    "2nd Srv Pts Won %":  "p_2ndWonPct",
    "BP Conv %":          "p_bpConvPct",
    "UE per Game":        "p_uePerGame",
    "Unforced Errors":    "p_ue",
    "Winners":            "p_winners",
    "Ret Pts Won":        "p_retPtsWon",
    "Svc Pts Won":        "p_svcPtsWon",
    "Aces":               "p_ace",
    "Double Faults":      "p_df",
    "1st Srv Speed":      "p_1stSrvSpeed",
    "2nd Srv Speed":      "p_2ndSrvSpeed",
    "Serve Rating":       "p_serveRating",
    "Return Rating":      "p_returnRating",
    "Net Pts Won":        "p_netPtsWon",
}

hm_cols = {k: v for k, v in heatmap_stats.items() if v in player_df.columns}
hm_df = player_df[list(hm_cols.values()) + ["won"]].dropna()
hm_df.columns = list(hm_cols.keys()) + ["Won"]
corr = hm_df.corr()

fig2, ax = plt.subplots(figsize=(14, 12))
fig2.patch.set_facecolor(BG)

mask = np.zeros_like(corr, dtype=bool)  # show full matrix
cmap = sns.diverging_palette(10, 130, s=85, l=40, as_cmap=True)

sns.heatmap(corr, ax=ax, cmap=cmap, center=0, vmin=-1, vmax=1,
            annot=True, fmt=".2f", annot_kws={"size": 7.5},
            linewidths=0.5, linecolor=BG,
            cbar_kws={"shrink": 0.75, "pad": 0.02})

ax.set_title("Correlation Matrix — Player Stats & Match Outcome",
             fontsize=13, fontweight="bold", pad=14, color=TEXT)
ax.tick_params(axis="x", rotation=45, labelsize=8)
ax.tick_params(axis="y", rotation=0,  labelsize=8)
ax.collections[0].colorbar.ax.tick_params(colors=TEXT, labelsize=8)

plt.tight_layout()
fig2.savefig(OUT_DIR / "fig2_correlation_heatmap.png", bbox_inches="tight", facecolor=BG)
plt.close(fig2)
print("Fig 2 done")

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 3 — Point-biserial correlations with Win (ranked bar chart)
# ═══════════════════════════════════════════════════════════════════════════════
pb_results = []
for label, col in hm_cols.items():
    valid = hm_df[[label, "Won"]].dropna()
    r, p = stats.pointbiserialr(valid["Won"], valid[label])
    pb_results.append({"Stat": label, "r": r, "p": p})

pb_df = pd.DataFrame(pb_results).sort_values("r", ascending=True)

fig3, ax = plt.subplots(figsize=(12, 8))
fig3.patch.set_facecolor(BG)

colors = [WINNER if r > 0 else LOSER for r in pb_df["r"]]
bars = ax.barh(pb_df["Stat"], pb_df["r"], color=colors, alpha=0.85, height=0.65)

# Significance markers
for i, (_, row) in enumerate(pb_df.iterrows()):
    sig = "***" if row["p"] < 0.001 else ("**" if row["p"] < 0.01 else ("*" if row["p"] < 0.05 else ""))
    x_pos = row["r"] + (0.005 if row["r"] >= 0 else -0.005)
    ha = "left" if row["r"] >= 0 else "right"
    ax.text(x_pos, i, f' {row["r"]:.3f}{sig}', va="center", fontsize=8,
            color=WINNER if row["r"] > 0 else LOSER, fontweight="bold")

ax.axvline(0, color=DIVIDER, lw=1.5)
ax.set_xlabel("Point-biserial correlation with winning (r)", fontsize=10)
ax.set_title("What Correlates With Winning? (*** p<0.001, ** p<0.01, * p<0.05)",
             fontsize=12, fontweight="bold", pad=12)
ax.set_xlim(pb_df["r"].min() - 0.12, pb_df["r"].max() + 0.14)
ax.grid(axis="x", alpha=0.35)
ax.tick_params(axis="y", labelsize=9)

# Legend
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=WINNER, label="Positive → more = better"),
                   Patch(color=LOSER,  label="Negative → more = worse")],
          loc="lower right", fontsize=8,
          facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)

plt.tight_layout()
fig3.savefig(OUT_DIR / "fig3_win_correlations_ranked.png", bbox_inches="tight", facecolor=BG)
plt.close(fig3)
print("Fig 3 done")

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 4 — Scatter plots: key individual stats vs winning
# ═══════════════════════════════════════════════════════════════════════════════
scatter_pairs = [
    ("1st Srv Pts Won %", "p_1stWonPct", True,  "Won most correlated serve stat"),
    ("Ret Pts Won",       "p_retPtsWon", False, "Return dominance"),
    ("UE per Game",       "p_uePerGame", False, "Errors cost matches"),
    ("Winners",           "p_winners",  False, "Attacking play"),
    ("BP Conv %",         "p_bpConvPct",True,  "Clutch converting"),
    ("2nd Srv Pts Won %", "p_2ndWonPct",True,  "Serve under pressure"),
]

fig4, axes = plt.subplots(2, 3, figsize=(18, 11))
fig4.patch.set_facecolor(BG)
fig4.suptitle("Individual Stat vs Win Rate", fontsize=14, fontweight="bold",
              color=TEXT, y=0.99)

for ax, (label, col, is_pct, subtitle) in zip(axes.flat, scatter_pairs):
    sub = hm_df[[label, "Won"]].dropna()
    vals = sub[label] * 100 if is_pct else sub[label]

    # Bin into deciles and compute win rate per bin
    sub2 = pd.DataFrame({"val": vals, "won": sub["Won"]})
    sub2["bin"] = pd.qcut(sub2["val"], q=10, duplicates="drop")
    binned = sub2.groupby("bin", observed=True).agg(
        win_rate=("won", "mean"),
        mid=("val", "mean"),
        n=("won", "count")
    ).reset_index()

    # Scatter individual points (jittered won/lost)
    won_pts  = sub2[sub2["won"] == 1]
    lost_pts = sub2[sub2["won"] == 0]
    ax.scatter(won_pts["val"],  np.random.uniform(0.55, 0.95, len(won_pts)),
               color=WINNER, alpha=0.08, s=8)
    ax.scatter(lost_pts["val"], np.random.uniform(0.05, 0.45, len(lost_pts)),
               color=LOSER,  alpha=0.08, s=8)

    # Win rate line
    ax2 = ax.twinx()
    ax2.plot(binned["mid"], binned["win_rate"], color=ACCENT, lw=2.5,
             marker="o", markersize=5, zorder=5)
    ax2.set_ylim(0, 1.0)
    ax2.set_ylabel("Win Rate", fontsize=8, color=ACCENT)
    ax2.tick_params(colors=ACCENT, labelsize=7)
    ax2.spines["right"].set_edgecolor(ACCENT)
    ax2.yaxis.label.set_color(ACCENT)

    # Regression line
    m, b, r, p, _ = stats.linregress(sub2["val"], sub2["won"])
    xs = np.linspace(sub2["val"].min(), sub2["val"].max(), 100)
    ax2.plot(xs, m*xs + b, color=ACCENT, lw=1.2, ls="--", alpha=0.5)

    r_pb, p_pb = stats.pointbiserialr(sub2["won"], sub2["val"])
    sig = "***" if p_pb < 0.001 else ("**" if p_pb < 0.01 else "*")
    unit = "%" if is_pct else ""
    ax.set_xlabel(f"{label}{unit}", fontsize=9)
    ax.set_ylabel("Player (jittered)", fontsize=8)
    ax.set_yticks([0.25, 0.75])
    ax.set_yticklabels(["Loser", "Winner"], fontsize=8)
    tidy(ax, title=f"{label}  r={r_pb:.3f}{sig}", grid=False)
    ax.text(0.97, 0.05, subtitle, transform=ax.transAxes, ha="right", va="bottom",
            fontsize=7, color=SUBTEXT, style="italic")

plt.tight_layout(rect=[0, 0, 1, 0.97])
fig4.savefig(OUT_DIR / "fig4_scatter_win_rate.png", bbox_inches="tight", facecolor=BG)
plt.close(fig4)
print("Fig 4 done")

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 5 — UE deep-dive: distribution, win rate buckets, and differential
# ═══════════════════════════════════════════════════════════════════════════════
fig5, axes = plt.subplots(1, 3, figsize=(18, 6))
fig5.patch.set_facecolor(BG)
fig5.suptitle("Unforced Errors — Deep Dive", fontsize=13, fontweight="bold",
              color=TEXT, y=1.01)

# 5a: UE distribution winner vs loser
ax = axes[0]
bins = np.linspace(0, 60, 31)
ax.hist(df["w_ue"], bins=bins, color=WINNER, alpha=0.65, label="Winner", density=True)
ax.hist(df["l_ue"], bins=bins, color=LOSER,  alpha=0.65, label="Loser",  density=True)
ax.axvline(df["w_ue"].mean(), color=WINNER, lw=2, ls="--")
ax.axvline(df["l_ue"].mean(), color=LOSER,  lw=2, ls="--")
ax.text(df["w_ue"].mean()+0.5, ax.get_ylim()[1]*0.9,
        f'μ={df["w_ue"].mean():.1f}', color=WINNER, fontsize=8)
ax.text(df["l_ue"].mean()+0.5, ax.get_ylim()[1]*0.8,
        f'μ={df["l_ue"].mean():.1f}', color=LOSER,  fontsize=8)
ax.legend(fontsize=8, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
tidy(ax, "UE Distribution", "Unforced Errors", "Density")

# 5b: Win rate by UE bucket
ax = axes[1]
ue_data = pd.DataFrame({
    "ue":  pd.concat([df["w_ue"], df["l_ue"]]).values,
    "won": pd.concat([pd.Series(np.ones(n)), pd.Series(np.zeros(n))]).values
})
ue_data["bucket"] = pd.cut(ue_data["ue"],
                            bins=[0,5,10,15,20,25,30,40,100],
                            labels=["1-5","6-10","11-15","16-20","21-25","26-30","31-40","40+"])
bkt = ue_data.groupby("bucket", observed=True).agg(
    win_rate=("won","mean"), count=("won","count")).reset_index()
colors_bkt = [WINNER if wr > 0.5 else LOSER for wr in bkt["win_rate"]]
bars = ax.bar(range(len(bkt)), bkt["win_rate"], color=colors_bkt, alpha=0.85)
ax.axhline(0.5, color=SUBTEXT, lw=1.2, ls="--")
for i, (wr, cnt) in enumerate(zip(bkt["win_rate"], bkt["count"])):
    ax.text(i, wr + 0.01, f"{wr:.0%}", ha="center", va="bottom", fontsize=8,
            fontweight="bold", color=WINNER if wr > 0.5 else LOSER)
    ax.text(i, 0.02, f"n={cnt}", ha="center", va="bottom", fontsize=6.5, color=SUBTEXT)
ax.set_xticks(range(len(bkt)))
ax.set_xticklabels(bkt["bucket"], rotation=30, ha="right", fontsize=8)
ax.set_ylim(0, 0.85)
tidy(ax, "Win Rate by UE Bucket", "Unforced Errors", "Win Rate")

# 5c: UE differential histogram
ax = axes[2]
diff = df["w_ue"] - df["l_ue"]
bins2 = np.linspace(-40, 40, 41)
ax.hist(diff[diff < 0], bins=bins2, color=WINNER, alpha=0.75,
        label="Winner had fewer UE")
ax.hist(diff[diff >= 0], bins=bins2, color=LOSER, alpha=0.75,
        label="Winner had more UE")
ax.axvline(0, color=TEXT, lw=1.5)
ax.axvline(diff.mean(), color=ACCENT, lw=2, ls="--")
ax.text(diff.mean()+0.5, ax.get_ylim()[1]*0.9,
        f'mean={diff.mean():.1f}', color=ACCENT, fontsize=8)
pct_fewer = (diff < 0).mean() * 100
ax.text(0.03, 0.92, f"{pct_fewer:.0f}% of matches:\nwinner had fewer UE",
        transform=ax.transAxes, fontsize=8.5, color=WINNER,
        bbox=dict(boxstyle="round,pad=0.3", fc=PANEL, ec=WINNER, alpha=0.7))
ax.legend(fontsize=7.5, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
tidy(ax, "UE Differential (Winner − Loser)", "UE Diff", "Count")

plt.tight_layout()
fig5.savefig(OUT_DIR / "fig5_ue_deepdive.png", bbox_inches="tight", facecolor=BG)
plt.close(fig5)
print("Fig 5 done")

# ═══════════════════════════════════════════════════════════════════════════════
# FIG 6 — 1st Serve deep-dive
# ═══════════════════════════════════════════════════════════════════════════════
fig6, axes = plt.subplots(1, 3, figsize=(18, 6))
fig6.patch.set_facecolor(BG)
fig6.suptitle("First Serve — Deep Dive", fontsize=13, fontweight="bold",
              color=TEXT, y=1.01)

# 6a: 1st serve % won distribution
ax = axes[0]
w_pct = df["w_1stWonPct"].dropna() * 100
l_pct = df["l_1stWonPct"].dropna() * 100
bins_pct = np.linspace(30, 100, 36)
ax.hist(w_pct, bins=bins_pct, color=WINNER, alpha=0.65, label="Winner", density=True)
ax.hist(l_pct, bins=bins_pct, color=LOSER,  alpha=0.65, label="Loser",  density=True)
ax.axvline(w_pct.mean(), color=WINNER, lw=2, ls="--")
ax.axvline(l_pct.mean(), color=LOSER,  lw=2, ls="--")
ax.text(w_pct.mean()+0.5, ax.get_ylim()[1]*0.88, f'μ={w_pct.mean():.1f}%', color=WINNER, fontsize=8)
ax.text(l_pct.mean()-8,   ax.get_ylim()[1]*0.75, f'μ={l_pct.mean():.1f}%', color=LOSER,  fontsize=8)
ax.legend(fontsize=8, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
tidy(ax, "1st Serve Pts Won %", "% Points Won on 1st Serve", "Density")

# 6b: Win rate by 1st serve pts won bucket
ax = axes[1]
srv_data = pd.DataFrame({
    "pct": pd.concat([df["w_1stWonPct"]*100, df["l_1stWonPct"]*100]).values,
    "won": pd.concat([pd.Series(np.ones(n)), pd.Series(np.zeros(n))]).values
}).dropna()
srv_data["bucket"] = pd.cut(srv_data["pct"],
                             bins=[0,50,60,65,70,75,80,85,100],
                             labels=["<50","50-60","60-65","65-70","70-75","75-80","80-85","85+"])
sbkt = srv_data.groupby("bucket", observed=True).agg(
    win_rate=("won","mean"), count=("won","count")).reset_index()
colors_s = [WINNER if wr > 0.5 else LOSER for wr in sbkt["win_rate"]]
ax.bar(range(len(sbkt)), sbkt["win_rate"], color=colors_s, alpha=0.85)
ax.axhline(0.5, color=SUBTEXT, lw=1.2, ls="--")
for i, (wr, cnt) in enumerate(zip(sbkt["win_rate"], sbkt["count"])):
    ax.text(i, wr+0.01, f"{wr:.0%}", ha="center", va="bottom", fontsize=8,
            fontweight="bold", color=WINNER if wr > 0.5 else LOSER)
    ax.text(i, 0.02, f"n={cnt}", ha="center", va="bottom", fontsize=6.5, color=SUBTEXT)
ax.set_xticks(range(len(sbkt)))
ax.set_xticklabels(sbkt["bucket"], rotation=30, ha="right", fontsize=8)
ax.set_ylim(0, 0.9)
tidy(ax, "Win Rate by 1st Srv Pts Won %", "1st Srv Pts Won %", "Win Rate")

# 6c: 1st serve speed vs 1st serve pts won % (hex density)
ax = axes[2]
speed_data = df[["w_1stSrvSpeed", "w_1stWonPct"]].dropna()
speed_data = speed_data[speed_data["w_1stSrvSpeed"] > 0]
hb = ax.hexbin(speed_data["w_1stSrvSpeed"], speed_data["w_1stWonPct"]*100,
               gridsize=25, cmap="YlGn", mincnt=1)
plt.colorbar(hb, ax=ax, label="Count", shrink=0.8).ax.tick_params(colors=TEXT, labelsize=7)
m, b, r, p, _ = stats.linregress(speed_data["w_1stSrvSpeed"], speed_data["w_1stWonPct"]*100)
xs = np.linspace(speed_data["w_1stSrvSpeed"].min(), speed_data["w_1stSrvSpeed"].max(), 100)
ax.plot(xs, m*xs+b, color=ACCENT, lw=2, ls="--", label=f"r={r:.2f}")
ax.legend(fontsize=8, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
tidy(ax, "Speed vs 1st Srv Pts Won % (Winners)", "1st Serve Speed (km/h)", "1st Srv Pts Won %")

plt.tight_layout()
fig6.savefig(OUT_DIR / "fig6_firstserve_deepdive.png", bbox_inches="tight", facecolor=BG)
plt.close(fig6)
print("Fig 6 done")

# ═══════════════════════════════════════════════════════════════════════════════
# Print summary stats table
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "="*65)
print("  SUMMARY: WINNER vs LOSER MEAN STATS")
print("="*65)
summary_stats = [
    ("1st Serve %",         "w_1stSrvPct",   "l_1stSrvPct",   True),
    ("1st Srv Pts Won %",   "w_1stWonPct",   "l_1stWonPct",   True),
    ("2nd Srv Pts Won %",   "w_2ndWonPct",   "l_2ndWonPct",   True),
    ("BP Conversion %",     "w_bpConvPct",   "l_bpConvPct",   True),
    ("Unforced Errors",     "w_ue",          "l_ue",          False),
    ("UE per Game",         "w_uePerGame",   "l_uePerGame",   False),
    ("Winners",             "w_winners",     "l_winners",     False),
    ("Return Pts Won",      "w_retPtsWon",   "l_retPtsWon",   False),
    ("Aces",                "w_ace",         "l_ace",         False),
    ("Double Faults",       "w_df",          "l_df",          False),
    ("1st Srv Speed",       "w_1stSrvSpeed", "l_1stSrvSpeed", False),
]
print(f"{'Stat':<24} {'Winner':>10} {'Loser':>10} {'Diff':>10}  p-value")
print("-"*65)
for label, wc, lc, is_pct in summary_stats:
    wv = df[wc].dropna() * (100 if is_pct else 1)
    lv = df[lc].dropna() * (100 if is_pct else 1)
    t, p = stats.ttest_ind(wv, lv)
    sig = "***" if p < 0.001 else ("**" if p < 0.01 else ("*" if p < 0.05 else "ns"))
    fmt = "{:.1f}%" if is_pct else "{:.2f}"
    print(f"{label:<24} {fmt.format(wv.mean()):>10} {fmt.format(lv.mean()):>10} "
          f"{fmt.format(wv.mean()-lv.mean()):>10}  {p:.2e} {sig}")

print("="*65)
print(f"\nAll figures saved to: {OUT_DIR}")
print("  fig1_winner_loser_distributions.png")
print("  fig2_correlation_heatmap.png")
print("  fig3_win_correlations_ranked.png")
print("  fig4_scatter_win_rate.png")
print("  fig5_ue_deepdive.png")
print("  fig6_firstserve_deepdive.png")