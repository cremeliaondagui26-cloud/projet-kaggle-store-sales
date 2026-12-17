"""Comparaison chronologique, gel du choix, contrôle final, réentraînement."""

import time
import joblib
import pandas as pd
import numpy as np
from .data import REPORT, MODEL, SUB, load, validate, H, GRAIN
from .forecast import (
    BASE,
    OPTIONS,
    FAMILIES,
    ORIGINS,
    features,
    holidays,
    fit,
    predict,
    rmsle,
    forecast,
)


def choose(scores):
    avg = scores.mean()
    ok = avg[(avg < avg[BASE]) & ((scores.lt(scores[BASE], axis=0)).sum() >= 2)]
    if ok.empty:
        return BASE
    return min(ok[ok <= ok.min() + 0.002].index, key=lambda k: (OPTIONS[k], avg[k]))


def main():
    train, test = load()
    for path in (REPORT, MODEL.parent, SUB.parent):
        path.mkdir(exist_ok=True)
    events = holidays()
    blocks = []
    records = []
    # Sept blocs d'apprentissage disjoints, puis origine glissante de 16 jours.
    for i in range(-7, 5):
        start = ORIGINS[0] + pd.Timedelta(days=H * i)
        past = train[
            train.date.between(start - pd.Timedelta(days=56), start, inclusive="left")
        ]
        target = (
            test
            if i == 4
            else train[
                train.date.between(
                    start, start + pd.Timedelta(days=H), inclusive="left"
                )
            ]
        )
        x = features(past, target[GRAIN + ["onpromotion"]], events)
        if i >= 0:
            X = pd.concat([b[0] for b in blocks[-7:]], ignore_index=True)
            Y = np.concatenate([b[1] for b in blocks[-7:]])
            if i == 3:
                scores = pd.DataFrame(records).pivot(
                    index="début", columns="modèle", values="RMSLE"
                )
                best = choose(scores)
                print("Choix figé", best, flush=True)
            for name in (OPTIONS if i < 4 else [best]):
                t = time.perf_counter()
                model = fit(name, X, Y)
                elapsed = time.perf_counter() - t
                pred = predict(model, x)
                if i == 4:
                    sub = test[["id"]].assign(sales=pred)
                    validate(sub, test)
                    joblib.dump(model, MODEL)
                    np.testing.assert_allclose(
                        forecast(joblib.load(MODEL), past, test), pred
                    )
                    sub.to_csv(SUB, index=False)
                    validate(pd.read_csv(SUB), test)
                else:
                    score = rmsle(target.sales.to_numpy(), pred)
                    records.append(
                        {
                            "début": str(start.date()),
                            "modèle": name,
                            "RMSLE": score,
                            "secondes": elapsed,
                        }
                    )
                    print(start.date(), name, round(score, 5), flush=True)
                    if i == 3 and name == best:
                        errors = target.copy()
                        errors["prediction"] = pred
                        errors["residu"] = errors.sales - pred
                        errors["log2"] = (np.log1p(errors.sales) - np.log1p(pred)) ** 2
                        errors.to_csv(REPORT / "erreurs.csv", index=False)
        if i < 4:
            blocks.append((x, target.sales.to_numpy()))
    results = pd.DataFrame(records)
    results.to_csv(REPORT / "fenetres.csv", index=False)
    summary = scores.T.copy()
    summary["validation"] = scores.mean()
    summary["dispersion"] = scores.std()
    summary["test"] = results.tail(len(OPTIONS)).set_index("modèle").RMSLE
    summary["gain"] = 1 - summary.validation / summary.loc[BASE, "validation"]
    summary["secondes"] = (
        results.iloc[: -len(OPTIONS)].groupby("modèle").secondes.mean()
    )
    summary["famille"] = [FAMILIES[OPTIONS[k]] for k in summary.index]
    summary["retenu"] = summary.index == best
    summary.sort_values("validation").to_csv(REPORT / "scores.csv")
    print(summary.to_string())


if __name__ == "__main__":
    main()
