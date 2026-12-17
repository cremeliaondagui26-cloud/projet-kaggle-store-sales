"""Service local partagé entre Streamlit et les tests."""

import pandas as pd
import joblib
from .data import MODEL, H
from .forecast import forecast


def load_model():
    return joblib.load(MODEL)


def series(df, store, family):
    out = df.loc[(df.store_nbr == store) & (df.family == family)].sort_values("date")
    if out.empty:
        raise ValueError("Choisissez un magasin et une famille disponibles.")
    return out


def generate(model, history, plan, promo=None):
    if (
        len(plan) != H
        or plan.date.nunique() != H
        or history.date.max() >= plan.date.min()
    ):
        raise ValueError("Dates incompatibles avec la période de démonstration.")
    if promo is not None:
        if not isinstance(promo, int) or promo < 0 or promo > history.onpromotion.max():
            raise ValueError("Scénario hors de la plage observée.")
        plan = plan.assign(onpromotion=promo)
    out = plan[["date", "store_nbr", "family", "onpromotion"]].copy()
    out["sales"] = forecast(model, history, plan)
    return out


def export(frame):
    return frame.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8-sig")
