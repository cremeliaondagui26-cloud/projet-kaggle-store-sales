"""Distributions descriptives pour la soutenance, sans usage en entraînement."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
from .data import REPORT, read


def draw(values, oil):
    fig, ax = plt.subplots(figsize=(12, 6.75))
    fig.subplots_adjust(left=0.10, right=0.95, top=0.74, bottom=0.22)
    navy, teal, orange = "#102F47", "#00766F", "#B74919"
    fig.text(
        0.055,
        0.90,
        (
            "Prix du pétrole WTI"
            if oil
            else "Volumes de ventes par magasin, famille et jour"
        ),
        fontsize=25,
        color=navy,
        weight="bold",
    )
    total = len(values)
    v = values.dropna()
    if oil:
        edges = np.arange(5 * np.floor(v.min() / 5), v.max() + 5, 5)
        ax.hist(
            v,
            bins=edges,
            weights=np.ones(len(v)) * 100 / len(v),
            color=teal,
            rwidth=0.9,
        )
        ax.set_xlabel("Prix du baril en dollars américains", labelpad=10)
        ax.set_xticks(edges[::2])
        ax.axvline(v.median(), color=orange, linewidth=2, linestyle="--")
        ax.text(
            v.median() + 1,
            0.95,
            f"Médiane  {v.median():.2f} $".replace(".", ","),
            transform=ax.get_xaxis_transform(),
            va="top",
            color=orange,
            weight="bold",
        )
        sub = f"{len(v):,} cours observés de 2013 à août 2017, hors {total-len(v)} valeurs manquantes".replace(
            ",", " "
        )
        foot = "Source : Kaggle Store Sales, oil.csv. Chaque barre regroupe une tranche de 5 dollars. Il s’agit du pétrole, pas des articles."
        name = "prix_petrole"
    else:
        labels = ["0", "]0 ; 1]", "]1 ; 10]", "]10 ; 100]", "]100 ; 1 000]", "> 1 000"]
        counts = np.histogram(
            v,
            bins=[
                -1,
                np.nextafter(0.0, 1.0),
                *np.nextafter([1.0, 10.0, 100.0, 1000.0], np.inf),
                np.inf,
            ],
        )[0]
        bars = ax.bar(
            labels, 100 * counts / total, color=[orange] + [teal] * 5, width=0.69
        )
        ax.bar_label(
            bars,
            labels=[f"{100*k/total:.1f} %".replace(".", ",") for k in counts],
            padding=6,
            color=navy,
            weight="bold",
        )
        ax.set_ylim(0, 115 * counts.max() / total)
        ax.set_xlabel("Volume vendu par observation", labelpad=10)
        n = f"{total:,}".replace(",", " ")
        mean = f"{v.mean():.1f}".replace(".", ",")
        sub = f"Sur {n} observations, la médiane vaut {v.median():.0f} et la moyenne atteint {mean}."
        foot = "Source : Kaggle Store Sales, train.csv. Les classes ont des amplitudes différentes. Les volumes incluent des produits pesés."
        name = "distribution_ventes"
    fig.text(0.056, 0.817, sub, fontsize=15, color=navy)
    fig.text(0.056, 0.048, foot, fontsize=10, color="#415969")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=navy, labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE6EB")
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    out = REPORT / "figures"
    out.mkdir(exist_ok=True, parents=True)
    fig.savefig(out / f"{name}.png", dpi=160)
    print(name, len(v), v.median(), v.mean())


if __name__ == "__main__":
    draw(read("oil").dcoilwtico, True)
    draw(read("train").sales, False)
