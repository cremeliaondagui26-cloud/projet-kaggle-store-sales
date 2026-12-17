"""Figures et bilan issus des fichiers d'évaluation locaux."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .data import REPORT
from .forecast import BASE, OPTIONS

TRAITS = [
    ("Lisible, immédiat", "Répète les anomalies"),
    ("Lisse les pics", "Réagit tard aux changements"),
    ("Rapide, coefficients partagés", "Effets additifs"),
    ("Interactions non linéaires", "Extrapolation limitée"),
]


def main():
    out = REPORT / "figures"
    out.mkdir(exist_ok=True)
    s = pd.read_csv(REPORT / "scores.csv", index_col=0)
    e = pd.read_csv(REPORT / "erreurs.csv")
    chosen = s[s.retenu].iloc[0]
    daily = e.groupby("date")[["sales", "prediction"]].sum()
    daily.columns = ["Réel", "Prévu"]
    plt.rcParams.update(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.figsize": (10, 5),
            "axes.prop_cycle": plt.cycler(color=["#124469", "#e47941"]),
        }
    )

    def save(ax, title, name, label):
        ax.set(title=title, xlabel="", ylabel=label)
        ax.figure.tight_layout()
        ax.figure.savefig(out / f"{name}.png", dpi=150)
        plt.close(ax.figure)

    save(
        daily.plot(marker="o", rot=30),
        "Les 16 jours du test local",
        "ventes",
        "Volume total",
    )
    save(
        s[["validation", "test"]]
        .rename(columns={"test": "test local"})
        .plot.bar(rot=20),
        "Erreur par configuration · plus bas = mieux",
        "modeles",
        "RMSLE",
    )
    save(
        e.residu.plot.hist(bins=80, logy=True),
        "Résidus positifs = sous-estimation",
        "residus",
        "Nombre de lignes (échelle log)",
    )
    lines = [
        "# Résultats locaux",
        "",
        f"Choix figé : **{chosen.name}**. Aucun score Kaggle disponible. Temps moyen de fit en secondes hors préparation et prédiction. Gain relatif sur la RMSLE moyenne de validation.",
        "",
        "Modèle | Famille | Validation | Écart type | Test | Secondes | Gain | Atout | Limite",
        "---|---|---:|---:|---:|---:|---:|---|---",
    ]
    for k, r in s.iterrows():
        a, l = TRAITS[OPTIONS[k]]
        lines.append(
            f"{k} | {r.famille} | {r.validation:.5f} | {r.dispersion:.5f} | {r.test:.5f} | {r.secondes:.5f} | {r.gain:.1%} | {a} | {l}"
        )
    lines += [
        "",
        "## Test du 31 juillet au 15 août 2017",
        "",
        f'Baisse de RMSLE face à la semaine répétée : {1-chosen.test/s.loc[BASE,"test"]:.1%}. Erreur absolue moyenne par ligne {e.residu.abs().mean():.2f}, biais moyen réel moins prévu {e.residu.mean():.2f}. Les unités diffèrent entre familles.',
        "",
        "![Ventes](figures/ventes.png)",
        "![Scores](figures/modeles.png)",
        "![Résidus](figures/residus.png)",
        "",
    ]
    for key, label in [
        ("store_nbr", "Magasin"),
        ("family", "Famille"),
        ("date", "Jour"),
    ]:
        v = np.sqrt(e.groupby(key).log2.mean()).sort_values()
        v.to_csv(REPORT / f"{key}.csv", header=["RMSLE"])
        print(key, v.tail(3), v.head(1))
        lines += [
            f"**{label}** · RMSLE minimale {v.idxmin()} ({v.min():.3f}), maximale {v.idxmax()} ({v.max():.3f}).",
            "",
            f"![{label}](figures/{key}.png)",
            "",
        ]
        save(
            v.tail(12).plot.barh(),
            f"{label} · les douze erreurs les plus élevées",
            key,
            "",
        )
    lines += [
        "Le gain persiste sur la quatrième période mais le score se dégrade. Les écarts entre segments justifient un contrôle humain. Le test a été consulté après le choix. Passer à 31 feuilles sur ce seul résultat biaiserait la comparaison. Les fichiers locaux fenetres.csv et erreurs.csv détaillent les calculs. Relancer python -m src.report après entraînement pour reconstruire les figures."
    ]
    print(lines[13:16])
    (REPORT / "RESULTATS.md").write_text(chr(10).join(lines), encoding="utf8")


if __name__ == "__main__":
    main()
