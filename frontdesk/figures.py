"""Recreate the decision figure with labels that also work in grayscale."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(rows, path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    ink, teal, red, grid = "#162f41", "#126858", "#a13c26", "#d2dce0"
    fig, axes = plt.subplots(1, 2, figsize=(7.48, 2.49))
    fig.subplots_adjust(left=.158, right=.947, bottom=.18, top=.765, wspace=.40)
    ys = [3.5, 2.5, 1, 0]
    for i, (ax, title, limit) in enumerate(zip(
            axes, ["Missed errors  /  200", "False alarms  /  400"], (14, 4))):
        values = [r["missed" if i == 0 else "false_flags"] for r in rows]
        top = 20 if i == 0 else 50
        bound = max(limit, *values)
        high = ((bound + top - 1) // top) * top
        ax.set_xlim(0, high * 1.11)
        ax.set_ylim(-.53, 4.12)
        ax.set_title(title, fontsize=11.4, color=ink, fontweight="bold", loc="left", pad=24)
        ax.set_yticks(ys)
        labels = ["Majority", "Sonnet 5.6", "Haiku 5.5", "Haiku 4.5"] if i == 0 else []
        ax.set_yticklabels(labels, color=ink, fontsize=10.3)
        ax.set_xticks(range(0, high + 1, top))
        ax.tick_params(axis="x", length=0, pad=3, labelcolor=ink, labelsize=9)
        ax.tick_params(axis="y", length=0, pad=9)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.axvspan(0, limit, color="#e2efec", lw=0, zorder=-2)
        ax.grid(axis="x", linewidth=.5, color=grid, zorder=-1)
        ax.axhline(1.75, color=grid, linewidth=.65)
        ax.axvline(limit, linewidth=1.05, color=ink, linestyle=(0, (3, 2)))
        for y, x in zip(ys, values):
            c = red if x > limit else teal
            ax.plot([0, x], [y, y], c=c, lw=2.4, solid_capstyle="butt")
            ax.scatter([x], [y], color=c, marker="s" if x > limit else "o", s=24,
                       zorder=4, clip_on=False)
            labx = x + high * .034
            if x <= limit and 0 <= (limit - x) / high <= .105:
                labx = limit + high * .035
            ax.text(labx, y, str(x), va="center", ha="left", fontsize=10.1, color=ink,
                    fontweight="bold", bbox=dict(pad=.5, facecolor="white", edgecolor="none", alpha=.88))
        ax.annotate(f"Limit  {limit}", xy=(limit, 4.11), xycoords="data",
                    xytext=(.28, 1.095), textcoords="axes fraction", fontsize=9.8,
                    ha="left", va="center", color=ink,
                    arrowprops=dict(arrowstyle="-", color=ink, lw=.9, linestyle="--",
                                    shrinkA=2, shrinkB=0))
    fig.savefig(Path(path), format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
