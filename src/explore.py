"""Complément à l'EDA, arrêté avant les fenêtres de comparaison."""

from .data import load, read, REPORT
import pandas as pd
import numpy as np


def main():
    train, test = load()
    REPORT.mkdir(exist_ok=True)
    lines = [
        "# Contrôles et analyse complémentaire",
        "",
        "Fichier | Lignes | Cases vides | Doublons de lignes complètes",
        "---|---:|---:|---:",
    ]
    for name in [
        "train",
        "test",
        "stores",
        "holidays_events",
        "oil",
        "transactions",
        "sample_submission",
    ]:
        df = {"train": train, "test": test}.get(name)
        if df is None:
            df = read(name)
        lines.append(
            f"{name} | {len(df)} | {df.isna().sum().sum()} | {df.duplicated().sum()}"
        )
    t = train[train.date < "2017-06-13"]
    j = t.groupby("date").sales.sum().asfreq("D")
    s = t.groupby("store_nbr").sales.sum() / j.count()
    f = t.groupby("family", observed=True).sales.sum() / j.count()
    oil = read("oil").set_index("date").dcoilwtico
    tx = read("transactions").groupby("date").transactions.sum()
    h = read("holidays_events")
    h = h[
        (h.locale == "National") & (h.date >= j.index.min()) & (h.date <= j.index.max())
    ]
    days = h[
        ~h.transferred & h.type.isin(["Holiday", "Transfer", "Additional", "Bridge"])
    ]
    promo = t.groupby(t.onpromotion.gt(0)).sales.mean()
    payday = (j.index.day == 15) | j.index.is_month_end

    def avg(a, b):
        return j.loc[a:b].mean()

    lines += [
        "",
        "## Période du 1er janvier 2013 au 12 juin 2017",
        "",
        f'- 54 magasins × 33 familles chaque jour observé. Jours absents du train complet : {pd.date_range(train.date.min(),train.date.max()).difference(train.date.unique()).strftime("%Y-%m-%d").tolist()}. Aucune imputation en zéro.',
        f"- Zéros {t.sales.eq(0).mean():.1%}, médiane {t.sales.median():.1f}, maximum {t.sales.max():.0f}. Garder les pics, stabiliser par log(1 + ventes).",
        f'- Total moyen quotidien en 2013 puis 2016 : {j["2013"].mean():.0f} et {j["2016"].mean():.0f}. Adapter le niveau sur les dernières semaines.',
        f'- Autocorrélation du total à 1, 7 et 28 jours : {", ".join(f"{j.autocorr(k):.3f}" for k in (1,7,28))}. Tester des profils par jour de semaine. Les tendances communes gonflent les corrélations.',
        f"- Magasins extrêmes par jour : n° {s.idxmin()} ({s.min():.0f}) et n° {s.idxmax()} ({s.max():.0f}). Familles : {f.idxmin()} ({f.min():.1f}) à {f.idxmax()} ({f.max():.0f}). Conserver un historique distinct par couple. Ouvertures récentes et unités différentes limitent les comparaisons.",
        f"- Moyenne par ligne avec promotion {promo[True]:.1f}, sans {promo[False]:.1f}. Tester le nombre annoncé et le comparer au niveau habituel. Sélection des articles et période confondent cet effet.",
        f"- Total moyen les 15 et fins de mois {j[payday].mean():.0f}, autres jours {j[~payday].mean():.0f}. Tester un indicateur de paie, sans présumer du jour effectif du salaire.",
        f'- {h.transferred.sum()} événements nationaux déplacés, {days.type.eq("Transfer").sum()} reports effectifs. Jours nationaux retenus {j[j.index.isin(days.date)].mean():.0f} contre {j[~j.index.isin(days.date)].mean():.0f} ailleurs. Utiliser uniquement les dates effectives, sans multiplier les lignes. Les fêtes locales nécessitent une correspondance géographique.',
        f"- Corrélation de Pearson des totaux avec pétrole {j.corr(oil):.2f}, transactions {j.corr(tx):.2f} sur dates communes. Écarter ces valeurs futures inconnues, même si corrélées.",
        f'- Séisme du 16 avril 2016. Moyenne journalière du 2 au 15 avril {avg("2016-04-02","2016-04-15"):.0f}, du 16 au 29 {avg("2016-04-16","2016-04-29"):.0f}. Deux périodes de deux semaines, sans contrôle des autres facteurs. Prévoir une revue humaine lors de chocs, sans variable anticipant le séisme.',
        "",
        "Source du contexte et des transferts : [Kaggle, données](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).",
    ]
    (REPORT / "EDA.md").write_text(chr(10).join(lines), encoding="utf8")
    print(*lines, sep=chr(10))


if __name__ == "__main__":
    main()
