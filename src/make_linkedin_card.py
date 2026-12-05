"""Render the 1200x630 social card used as the LinkedIn project thumbnail."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

NAVY = "#1F3B57"
RED = "#C0492B"
GREY = "#6B7785"
INK = "#1A1A1A"

fig = plt.figure(figsize=(12, 6.3), dpi=100)
fig.patch.set_facecolor("white")

# Header: repo path
fig.text(0.055, 0.90, "sanakasripathirao / olist-ecommerce-sql",
         fontsize=15, color=GREY, family="DejaVu Sans")
fig.text(0.055, 0.80, "Late delivery costs 1.7 review stars",
         fontsize=30, color=INK, weight="bold", family="DejaVu Sans")
fig.text(0.055, 0.73, "99,441 orders  ·  8 relational tables  ·  SQL joins, CTEs, window functions",
         fontsize=13, color=GREY, family="DejaVu Sans")

# Chart area
ax = fig.add_axes([0.055, 0.14, 0.50, 0.50])
ax.set_facecolor("white")
bars = ax.bar(["on time or early", "late"], [4.30, 2.57],
              color=[NAVY, RED], width=0.55)
for bar, value in zip(bars, [4.30, 2.57]):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 0.12, f"{value:.2f}",
            ha="center", va="bottom", fontsize=17, weight="bold", color=INK)
ax.set_ylim(0, 5)
ax.set_ylabel("average review score (1–5)", fontsize=12, color=GREY)
ax.tick_params(axis="x", labelsize=12, colors=INK, length=0)
ax.tick_params(axis="y", labelsize=11, colors=GREY, length=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#D5D9DD")
ax.grid(axis="y", color="#EDF0F2", linewidth=1)
ax.set_axisbelow(True)

# Right-hand callout
fig.patches.append(Rectangle((0.62, 0.14), 0.325, 0.50, transform=fig.transFigure,
                             facecolor="#F4F6F8", edgecolor="none"))
fig.text(0.645, 0.55, "−40%", fontsize=44, color=RED, weight="bold", family="DejaVu Sans")
fig.text(0.645, 0.47, "review score when an\norder arrives late", fontsize=13, color=INK,
         family="DejaVu Sans", linespacing=1.5)
fig.text(0.645, 0.28, "Q10 was confounded;\nre-tested on first orders:\n2.51% vs 3.04%, p = 0.0096",
         fontsize=10.5, color=GREY, family="DejaVu Sans", linespacing=1.6)

fig.text(0.055, 0.045, "github.com/sanakasripathirao/olist-ecommerce-sql",
         fontsize=11, color=GREY, family="DejaVu Sans")

fig.savefig("output/linkedin_card.png", dpi=100, facecolor="white")
print("wrote output/linkedin_card.png")
