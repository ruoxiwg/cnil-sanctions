# Shared matplotlib style for the notebooks and README images.

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK = "#26314F"
MUTED = "#6B6F7E"
GRID = "#E4E2E7"
NAVY = "#3A5A98"     # ordinary procedure / main series
AMBER = "#C08A3E"    # simplified procedure / highlight
GREY = "#A9ADB8"


def setup():
    plt.rcParams.update({
        "figure.figsize": (9, 4.6),
        "figure.dpi": 110,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": GRID,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "legend.frameon": False,
    })


def euros(x, pos=None):
    if x >= 1e9:
        return f"{x / 1e9:.3g} Md€"
    if x >= 1e6:
        return f"{x / 1e6:.3g} M€"
    if x >= 1e3:
        return f"{x / 1e3:.3g} k€"
    return f"{x:.3g} €"


euro_fmt = FuncFormatter(euros)


def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=MUTED, fontsize=10, va="bottom")
