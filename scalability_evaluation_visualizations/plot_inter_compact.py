"""
Inter-variant summarization computation time decomposed by hierarchy level.
Reproduces Figure 5 from the paper using P2P_Random_32_hierarchy_f.csv.
"""

import csv
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# ── Load data ───────────────────────────────────────────────────────────────
with open("performance_results/P2P_Random_32_hierarchy_f_memo_compare_long.csv") as f:
    rows = list(csv.DictReader(f))

levels = [1, 2, 3, 4, 5]
mean_mapping = []
mean_clustering = []
mean_summarization = []

for level in levels:
    subset = [r for r in rows if int(r["Level"]) == level]
    mean_mapping.append(np.mean([float(r["Mapping Time"]) for r in subset]))
    mean_clustering.append(np.mean([float(r["Clustering Time"]) for r in subset]))
    mean_summarization.append(np.mean([float(r["Summarization Time"]) for r in subset]))

mean_mapping = np.array(mean_mapping)
mean_clustering = np.array(mean_clustering)
mean_summarization = np.array(mean_summarization)

# ── Figure setup ────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(4.5, 3.2))

bar_width = 0.55
x = np.array(levels)

# Stacked bars: mapping (bottom), clustering (middle), summarization (top)
colors = {"mapping": "#4878A8", "clustering": "#E8913A", "summarization": "#5FAD56"}

bars1 = ax.bar(
    x,
    mean_mapping,
    bar_width,
    label="Distance Calculation",
    color=colors["mapping"],
    edgecolor="white",
    linewidth=0.4,
)
bars2 = ax.bar(
    x,
    mean_clustering,
    bar_width,
    bottom=mean_mapping,
    label="Inter-Variant Matching",
    color=colors["clustering"],
    edgecolor="white",
    linewidth=0.4,
)
bars3 = ax.bar(
    x,
    mean_summarization,
    bar_width,
    bottom=mean_mapping + mean_clustering,
    label="Inter-Variant Summarization",
    color=colors["summarization"],
    edgecolor="white",
    linewidth=0.4,
)

# ── Axes ────────────────────────────────────────────────────────────────────
ax.set_xlabel("Hierarchy Level", fontsize=9)
ax.set_ylabel("Average Time (in s)", fontsize=9)
ax.set_xticks(levels)
ax.tick_params(labelsize=8)
ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
ax.yaxis.set_minor_locator(ticker.MultipleLocator(5))
ax.set_ylim(0, 75)

# Grid
ax.grid(True, which="major", axis="y", linewidth=0.4, color="#cccccc", alpha=0.6)
ax.grid(True, which="minor", axis="y", linewidth=0.2, color="#e0e0e0", alpha=0.4)
ax.set_axisbelow(True)

# Legend
ax.legend(
    fontsize=7.5,
    loc="upper left",
    frameon=True,
    framealpha=0.9,
    edgecolor="#cccccc",
    handletextpad=0.4,
    borderpad=0.4,
)

fig.tight_layout(pad=0.6)
fig.savefig(
    "inter_variant_scalability_memo_compare_long.pdf", dpi=300, bbox_inches="tight"
)
fig.savefig(
    "inter_variant_scalability_memo_compare_long.png", dpi=300, bbox_inches="tight"
)
print("Saved: inter_variant_scalability.pdf / .png")
plt.close()
