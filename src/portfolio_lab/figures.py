"""Static, opaque figures for the GitHub overview."""
from io import BytesIO

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from PIL import Image

from .allocation import NAMES
from .data import CFG

COLORS = ["#193858", "#006e63", "#a14c05", "#57658b"]
STYLES = ["-", "--", "-.", ":"]
INK = "#122e45"
GRID = "#d9e3e7"


def panel(number, title, caption, height=5.1):
    fig, ax = plt.subplots(figsize=(11, height))
    fig.subplots_adjust(left=.095, right=.965, top=1-1.10/height, bottom=.99/height)
    fig.text(.055, 1-.34/height, f"{number:02}    {title}", fontsize=18, weight="bold", color=INK)
    fig.text(.055, 1-.70/height, caption, fontsize=11, color="#395369")
    fig.text(.055, .15/height, "PivotalPath  /  novembre 2026     •     Calculs PortfolioLab     •     CC BY-NC 4.0",
             color="#455e6b", size=9)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=INK, labelsize=10)
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, path):
    with BytesIO() as raw:
        fig.savefig(raw, format="png", dpi=150, facecolor="white")
        raw.seek(0)
        Image.open(raw).convert("RGB").save(path)
    plt.close(fig)


def timeline(ax):
    ax.set_xticks(np.arange(0, 133, 12), [str(y) for y in range(2014, 2026)])
    ax.set_xlim(0, 132)


def legend(fig):
    fig.legend(loc="lower center", ncol=4, frameon=False, handlelength=3.2,
               bbox_to_anchor=(.5, .046), labelcolor=INK, fontsize=10)


def figures(d, folder):
    series = d["returns"].query("bps == 10")
    for number, (key, title, label) in enumerate([
        ("wealth", "Valeur de 100 USD investis", "USD"),
        ("drawdown", "Recul par rapport au dernier sommet", "%")], 1):
        fig, ax = panel(number, title, f"Fin décembre 2014 – décembre 2025    /    {label} en fin de mois    /    10 pb par unité de rotation")
        for i, (kind, name) in enumerate(NAMES.items()):
            v = series.loc[series.strategy == kind, key]
            y = np.r_[100, v] if key == "wealth" else np.r_[0, v * 100]
            ax.plot(y, color=COLORS[i], ls=STYLES[i], lw=2.1, label=name)
        timeline(ax)
        legend(fig)
        save(fig, folder / f"{key}.png")

    w = d["weights"]
    fig, first = panel(4, "Poids mensuels par indice", "Janvier 2015 – décembre 2025    /    Cibles avant rendement    /    1/N reste à 10 % par indice", 9.7)
    first.remove()
    cmap = LinearSegmentedColormap.from_list("weights", ["#f3f6f7", "#74b9aa", "#00544e"])
    for i, (kind, name) in enumerate(list(NAMES.items())[1:]):
        ax = fig.add_axes([.1, .68 - .275*i, .86, .19])
        z = w.loc[w.strategy == kind, CFG["assets"]].values.T
        plot = ax.imshow(z * 100, vmin=0, vmax=20, cmap=cmap, aspect="auto", interpolation="nearest")
        ax.set_yticks(range(10), CFG["assets"])
        ax.set_xticks(np.arange(0, 132, 12), range(2015, 2026))
        ax.tick_params(length=0, pad=6, labelsize=9, colors=INK)
        ax.spines[:].set_visible(False)
        ax.set_title(name, loc="left", color=COLORS[i+1], weight="bold", pad=9)
    bar = fig.colorbar(plot, cax=fig.add_axes([.55, .067, .41, .012]), orientation="horizontal")
    bar.set_ticks([0, 5, 10, 15, 20], labels=["0 %", "5 %", "10 %", "15 %", "20 %"])
    bar.outline.set_visible(False)
    save(fig, folder / "weights.png")

    fig, ax = panel(5, "Frontière efficiente estimée", "Janvier 2021 – décembre 2025    /    Moyennes historiques et covariance de Ledoit-Wolf    /    Sans frais")
    f = d["frontier"]
    ax.plot(f.volatility*100, f.expected*100, color=COLORS[1], lw=2.5)
    ax.scatter(f.volatility.iloc[[0, -1]]*100, f.expected.iloc[[0, -1]]*100, color=INK, s=60, zorder=4)
    for j, txt, dx, dy, align in [(0, "Variance minimale", 14, 2, "left"),
                                  (-1, "Rendement estimé maximal", -5, -27, "right")]:
        ax.annotate(txt, (100*f.volatility.iloc[j], 100*f.expected.iloc[j]), xytext=(dx, dy),
                    textcoords="offset points", ha=align, color=INK, weight="bold")
    ax.set_xlabel("Volatilité annualisée (%)", color=INK, labelpad=8)
    ax.set_ylabel("Moyenne annualisée (%)", color=INK, labelpad=8)
    save(fig, folder / "frontier.png")

    fig, ax = panel(3, "Sharpe net selon le coût de rotation", "Janvier 2015 – décembre 2025    /    Ratio annualisé, sans unité    /    Taux sans risque de 0 %")
    for i, (kind, name) in enumerate(NAMES.items()):
        group = d["metrics"].query("period == 'all' and strategy == @kind")
        ax.plot(group.bps, group.sharpe, color=COLORS[i], ls=STYLES[i], lw=2,
                marker="o", label=name)
        for x, y in zip(group.bps, group.sharpe):
            ax.annotate(f"{y:.3f}".replace(".", ","), (x, y), xytext=(0, 9),
                        textcoords="offset points", color=COLORS[i], ha="center", weight="bold")
    ax.margins(x=.08, y=.16)
    ax.set_xticks([0, 10, 25], ["0 pb", "10 pb", "25 pb"])
    legend(fig)
    save(fig, folder / "costs.png")
