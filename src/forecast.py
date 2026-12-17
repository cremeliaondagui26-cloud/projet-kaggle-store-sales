"""Une origine commune et seize horizons directs. Aucune vente future en entrée."""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from .data import KEY, GRAIN, H, read

BASE = "Semaine"
OPTIONS = {
    BASE: 0,
    "Profil 4": 1,
    "Profil 8": 1,
    "Ridge 10": 2,
    "Ridge 1000": 2,
    "Boost 15": 3,
    "Boost 31": 3,
}
FAMILIES = [
    "Naïf saisonnier",
    "Moyenne logarithmique",
    "Régression linéaire",
    "Arbres séquentiels",
]
ORIGINS = pd.date_range("2017-06-13", periods=5, freq="16D")


def holidays():
    h = read("holidays_events")
    return h.loc[
        (h.locale == "National")
        & ~h.transferred
        & h.type.isin(["Holiday", "Transfer", "Additional", "Bridge"]),
        "date",
    ].unique()


def features(history, plan, events):
    """Chaque colonne de la matrice historique représente un couple magasin-famille."""
    start = plan.date.min()
    dates = pd.date_range(start, periods=H)
    days = pd.date_range(start - pd.Timedelta(days=56), periods=56)
    past = history.loc[history.date.isin(days)]
    grid = past.pivot(index="date", columns=KEY, values="sales").reindex(days)
    pairs = grid.columns
    n = len(pairs)
    if (
        n == 0
        or grid.isna().any().any()
        or len(plan) != H * n
        or plan.duplicated(GRAIN).any()
    ):
        raise ValueError("Il faut 56 jours complets et un plan de 16 jours par série.")
    order = pd.MultiIndex.from_frame(plan[KEY])
    col = pairs.get_indexer(order)
    day = dates.get_indexer(plan.date)
    if (
        min(col.min(), day.min()) < 0
        or plan.onpromotion.isna().any()
        or (plan.onpromotion < 0).any()
    ):
        raise ValueError("Série, calendrier ou promotion invalide")
    logs = np.log1p(grid.to_numpy())
    promo = past.pivot(index="date", columns=KEY, values="onpromotion").reindex(
        index=days, columns=pairs
    )
    # J+1 copie J-6, J+8 aussi. Aucun accès aux cibles de la fenêtre.
    weekly = logs.reshape(8, 7, n)[:, day % 7, col]
    dow = plan.date.dt.day_of_week.to_numpy()
    x = {
        "last": weekly[-1],
        "w4": weekly[-4:].mean(0),
        "w8": weekly.mean(0),
        "recent": logs[-7:].mean(0)[col],
        "level": logs[-28:].mean(0)[col],
        "spread": logs[-28:].std(0)[col],
        "zeros": (logs[-28:] == 0).mean(0)[col],
        "promo": np.log1p(plan.onpromotion.to_numpy()),
        "usual": np.log1p(promo.to_numpy()[-28:].mean(0)[col]),
        "pay": ((plan.date.dt.day == 15) | plan.date.dt.is_month_end).to_numpy(),
        "holiday": plan.date.isin(events).to_numpy(),
        "weekend": dow >= 5,
        "horizon": day + 1,
    }
    x.update({f"d{k}": dow == k for k in range(6)})
    return pd.DataFrame(x, dtype=float)


def fit(name, x, y):
    if name not in OPTIONS:
        raise ValueError("Modèle inconnu")
    estimator = None
    if name.startswith("Ridge"):
        estimator = make_pipeline(StandardScaler(), Ridge(alpha=int(name.split()[1])))
    if name.startswith("Boost"):
        estimator = HistGradientBoostingRegressor(
            max_leaf_nodes=int(name.split()[1]),
            max_iter=80,
            learning_rate=0.1,
            l2_regularization=2,
            early_stopping=False,
            random_state=42,
        )
    if estimator is not None:
        with threadpool_limits(2):
            estimator.fit(x, np.log1p(y))
    return name, estimator


def predict(model, x):
    name, estimator = model
    if estimator is None:
        z = x[{BASE: "last", "Profil 4": "w4", "Profil 8": "w8"}[name]].to_numpy()
    else:
        with threadpool_limits(2):
            z = estimator.predict(x)
    out = np.maximum(0, np.expm1(z))
    if not np.isfinite(out).all():
        raise ValueError("Prévisions non finies")
    return out


def forecast(model, history, plan):
    return predict(model, features(history, plan, holidays()))


def rmsle(y, p):
    y, p = np.asarray(y), np.asarray(p)
    if (
        y.shape != p.shape
        or y.size == 0
        or not np.isfinite([y, p]).all()
        or min(y.min(), p.min()) < 0
    ):
        raise ValueError("Volumes incompatibles avec la RMSLE")
    return np.sqrt(np.mean((np.log1p(y) - np.log1p(p)) ** 2))
