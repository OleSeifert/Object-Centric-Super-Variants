"""
Compact visualization of intra-variant summarization scalability.
Combines Figures 4a, 4b, and 4c from the original paper into a single scatter plot
with ellipsoid cluster overlays per summarization count.
"""

import csv
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.patches as mpatches
import numpy as np

# ── Load data ───────────────────────────────────────────────────────────────
with open("performance_results/P2P_Intra_Statistics_NON_memo_final.csv") as f:
    rows = list(csv.DictReader(f))

valid = [r for r in rows if int(r["Number of Summarizations"]) > 0]

events = np.array([int(r["Number of Events"]) for r in valid])
times = np.array([float(r["Total Time"]) for r in valid])
n_summ = np.array([int(r["Number of Summarizations"]) for r in valid])


def confidence_ellipse(x, y, ax, n_std=1.8, **kwargs):
    """Draw a covariance-based ellipse around the point cloud."""
    if len(x) < 3:
        return None
    cov = np.cov(x, y)
    eigvals, eigvecs = np.linalg.eigh(cov)
    # Sort by largest eigenvalue
    order = eigvals.argsort()[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    angle = np.degrees(np.arctan2(eigvecs[1, 0], eigvecs[0, 0]))
    width, height = 2 * n_std * np.sqrt(eigvals)
    ellipse = mpatches.Ellipse(
        xy=(np.mean(x), np.mean(y)),
        width=width,
        height=height,
        angle=angle,
        **kwargs,
    )
    ax.add_patch(ellipse)
    return ellipse


# ── Figure setup ────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(4.5, 3.2))

palette = {1: "#4878A8", 2: "#E8913A", 4: "#5FAD56"}
palette_fill = {1: "#4878A820", 2: "#E8913A20", 4: "#5FAD5620"}
labels = {1: "1 summarization", 2: "2 summarizations", 4: "4 summarizations"}

rng = np.random.default_rng(42)

# Draw ellipses first (behind points)
for s in [1, 2, 4]:
    mask = n_summ == s
    jitter = rng.uniform(-0.25, 0.25, size=mask.sum())
    ex = events[mask] + jitter
    ey = times[mask]
    confidence_ellipse(
        ex,
        ey,
        ax,
        n_std=2.0,
        facecolor=palette_fill[s],
        edgecolor=palette[s],
        linewidth=1.2,
        linestyle="-",
        zorder=1,
    )

# Reset jitter seed so points land in the same spots
rng = np.random.default_rng(42)

for s in [1, 2, 4]:
    mask = n_summ == s
    jitter = rng.uniform(-0.25, 0.25, size=mask.sum())
    ax.scatter(
        events[mask] + jitter,
        times[mask],
        c=palette[s],
        label=labels[s],
        s=22,
        alpha=0.75,
        edgecolors="white",
        linewidths=0.3,
        zorder=3,
    )

# ── Axes ────────────────────────────────────────────────────────────────────
ax.set_xlabel("Number of events (nodes) per variant", fontsize=9)
ax.set_ylabel("Computation time (s)", fontsize=9)
ax.tick_params(labelsize=8)
ax.xaxis.set_major_locator(ticker.MultipleLocator(2))
ax.yaxis.set_major_locator(ticker.MultipleLocator(0.05))
ax.yaxis.set_minor_locator(ticker.MultipleLocator(0.025))
ax.set_xlim(6, 20)
ax.set_ylim(-0.01, 0.45)

# Grid — major + subtle minor for finer granularity
ax.grid(True, which="major", linewidth=0.4, color="#cccccc", alpha=0.6)
ax.grid(True, which="minor", linewidth=0.2, color="#e0e0e0", alpha=0.4)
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
fig.savefig("intra_variant_scalability_NON_memo_final.pdf", dpi=300, bbox_inches="tight")
# fig.savefig("intra_variant_scalability.png", dpi=300, bbox_inches="tight")
print("Saved: intra_variant_scalability.pdf / .png")
plt.close()
