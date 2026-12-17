"""Reconstitue le journal C3 à partir des mesures locales de Store Sales."""

import hashlib
import json
import platform

import numpy as np
import pandas as pd
import sklearn

from .data import ROOT, DATA, REPORT, SUB, read, validate
from .forecast import BASE, OPTIONS, ORIGINS, features, holidays
from .train import choose

RUN = ROOT / "MyLittleMLLab/runs/J6_competition"
QUESTIONS = {
    BASE: (
        "Répéter les sept derniers jours",
        "Le rythme hebdomadaire donne une référence.",
        "Référence sensible aux pics isolés.",
    ),
    "Profil 4": (
        "4 semaines, moyenne log1p par jour",
        "Lisser quatre semaines réduit le bruit.",
        "Meilleur que la semaine répétée.",
    ),
    "Profil 8": (
        "8 semaines, moyenne log1p par jour",
        "Allonger la fenêtre améliore la moyenne.",
        "Gain moyen sur quatre semaines, mais plus de dispersion.",
    ),
    "Ridge 10": (
        "StandardScaler puis Ridge alpha=10",
        "Combiner historique et calendrier améliore le profil.",
        "Gain sur les deux profils.",
    ),
    "Ridge 1000": (
        "StandardScaler puis Ridge alpha=1000",
        "Renforcer la pénalité stabilise la prévision.",
        "Léger gain moyen, dispersion légèrement supérieure à Ridge 10.",
    ),
    "Boost 15": (
        "HistGradientBoostingRegressor, 15 feuilles",
        "Les interactions améliorent la régression linéaire.",
        "Meilleure moyenne de validation, plus stable que Boost 31.",
    ),
    "Boost 31": (
        "HistGradientBoostingRegressor, 31 feuilles",
        "Plus de feuilles améliore la validation.",
        "Hypothèse contredite en moyenne. Meilleur test local après sélection.",
    ),
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    scores = pd.read_csv(REPORT / "scores.csv", index_col=0)
    measures = pd.read_csv(REPORT / "fenetres.csv")
    folds = measures.pivot(index="début", columns="modèle", values="RMSLE")
    dates = ORIGINS[:4].strftime("%Y-%m-%d").tolist()
    assert folds.index.tolist() == dates and set(folds) == set(OPTIONS)
    assert np.isfinite(folds).all().all()
    valid = folds.iloc[:3]
    best = choose(valid)
    assert best == scores.index[scores.retenu].item() == "Boost 15"
    records = []
    for i, (name, (config, hypothesis, conclusion)) in enumerate(QUESTIONS.items(), 1):
        row = scores.loc[name]
        np.testing.assert_allclose(
            [row.validation, row.test], [valid[name].mean(), folds[name].iloc[-1]]
        )
        if name.startswith("Boost"):
            config += ", 80 étapes, taux=0.1, L2=2, seed=42, sans arrêt anticipé"
        records.append(
            dict(
                id=f"E{i:02}",
                modele=name,
                famille=row.famille,
                configuration=config,
                hypothese_reconstituee=hypothesis,
                protocole="3 validations de 16 jours, RMSLE à minimiser",
                **{
                    f"validation_{date}": round(valid.loc[date, name], 6)
                    for date in dates[:3]
                },
                validation_moyenne=round(row.validation, 6),
                ecart_type=round(row.dispersion, 6),
                gain_validation_pct=round(100 * row.gain, 2),
                secondes_fit_moyen=row.secondes,
                test_local=round(row.test, 6),
                retenu=bool(row.retenu),
                interpretation=conclusion,
            )
        )
    plan = read("test")
    validate(pd.read_csv(SUB), plan)
    train = read("train")
    columns = features(train.tail(56 * 1782), plan, holidays()).columns.tolist()
    split = dict(
        departs_validation=dates[:3],
        depart_test_local=dates[3],
        horizon_jours=16,
        blocs_apprentissage=7,
        historique_jours=56,
    )
    hashes = {p.name: digest(p) for p in sorted(DATA.glob("*.csv"))}

    def fingerprint(obj):
        return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

    journal = dict(
        competition="store-sales-time-series-forecasting",
        mode="reel",
        provenance="Reconstitution après les essais depuis scores.csv et fenetres.csv. Les hypothèses ne constituent pas une trace antérieure aux essais. Rôles individuels non documentés.",
        quid=(ROOT / "docs/QUID.md").read_text(encoding="utf8"),
        split=split,
        raison_split="Respecter les dates communes et prévoir 16 jours sans ventes futures.",
        empreinte_donnees=fingerprint(hashes),
        sha256_sources=hashes,
        empreinte_split=fingerprint(split),
        protocole=fingerprint(
            [
                hashes,
                split,
                columns,
                digest(ROOT / "src/forecast.py"),
                digest(ROOT / "src/train.py"),
            ]
        ),
        cible="sales",
        metrique="RMSLE",
        positive_label=None,
        variables=columns,
        exclusions=["transactions futures", "pétrole futur", "ventes futures", "id"],
        configuration={r["modele"]: r["configuration"] for r in records},
        essais=records,
        choix_local=best,
        preuve_choix=f"{best} gagne les trois validations face à la semaine répétée. RMSLE moyenne {valid[best].mean():.5f} contre {valid[BASE].mean():.5f}. Choix figé avant test.",
        limites="Trois périodes proches, promotions supposées connues, aucune validation de Noël.",
        fichier=SUB.name,
        sha256_csv=digest(SUB),
        score_public=None,
        statut_soumission="Aucun dépôt vérifié",
        versions=dict(
            python=platform.python_version(),
            sklearn=sklearn.__version__,
            pandas=pd.__version__,
            numpy=np.__version__,
        ),
    )
    RUN.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(
        RUN / "experiences.csv", index=False, encoding="utf-8-sig"
    )
    (RUN / "journal_QUID.json").write_text(
        json.dumps(journal, ensure_ascii=False, indent=2), encoding="utf8"
    )
    assert (
        len(pd.read_csv(RUN / "experiences.csv"))
        == len(
            json.loads((RUN / "journal_QUID.json").read_text(encoding="utf8"))["essais"]
        )
        == 7
    )
    print(len(measures), "scores contrôlés,", len(records), "configurations,", best)


if __name__ == "__main__":
    main()
