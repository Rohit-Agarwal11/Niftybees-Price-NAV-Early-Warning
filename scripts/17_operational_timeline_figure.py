"""Create the paper's information-timing and operational-workload figure."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(12, 3.2))
ax.set_xlim(0, 12); ax.set_ylim(0, 3); ax.axis("off")
items = [
    (0.15, "Market close\nDate t", "ETF, index, VIX\nand liquidity known"),
    (2.55, "NAV gate\nDate t", "Current NAV or documented\ndelayed-NAV fallback"),
    (4.95, "Risk score", "Calculate today's score\nafter the information gate"),
    (7.35, "Online cutoff", "Compare with the most recent\n252 past scores only"),
    (9.75, "Next session\nDate t+1", "Observe outcome; never use it\nto set today's cutoff"),
]
for x, title, body in items:
    box = FancyBboxPatch((x, .65), 2.05, 1.55, boxstyle="round,pad=.04,rounding_size=.08",
                         facecolor="#F4F7FB", edgecolor="#1F4E78", linewidth=1.4)
    ax.add_patch(box)
    ax.text(x + 1.025, 1.72, title, ha="center", va="center", fontsize=10.2, weight="bold", color="#1F4E78")
    ax.text(x + 1.025, 1.08, body, ha="center", va="center", fontsize=8.5)
for x in [2.22, 4.62, 7.02, 9.42]:
    ax.add_patch(FancyArrowPatch((x, 1.43), (x + .26, 1.43), arrowstyle="-|>",
                                 mutation_scale=13, color="#5B6573", linewidth=1.3))
ax.text(6.0, .25, "Adaptive rolling-252 policy: 108 reviews across 702 held-out dates, detecting 29 of 65 events; realized workload is reported, not fixed retrospectively",
        ha="center", va="center", fontsize=9.5, color="#333333")
fig.tight_layout()
fig.savefig(FIG / "ETF_Operational_Timeline.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print(FIG / "ETF_Operational_Timeline.png")
