from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from retailforecast.pipeline import (
    DATA_DIR,
    MODEL_DIR,
    PROJECT_ROOT,
    forecast_recursive,
    load_forecast_inputs,
    load_release,
    load_training_tables,
)

st.set_page_config(
    page_title="RetailForecast AI",
    page_icon="📈",
    layout="wide",
)


@st.cache_resource(show_spinner="Chargement des données historiques…")
def get_tables():
    return load_training_tables(DATA_DIR)


@st.cache_data(show_spinner="Chargement du calendrier de prévision…")
def get_forecast_inputs():
    return load_forecast_inputs(DATA_DIR)


@st.cache_resource(show_spinner="Chargement du modèle local…")
def get_release():
    return load_release(MODEL_DIR)


def read_manifest() -> dict:
    path = MODEL_DIR / "manifest.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def show_dashboard() -> None:
    st.title("RetailForecast AI")
    st.write("Favorita · Équateur | Repérez les journées chargées avant de revoir le planning de votre magasin.")
    st.subheader("Anticiper les ventes pour mieux décider")
    st.info(
        "Démonstration historique de la compétition Store Sales : "
        "prévisions du 16 au 31 août 2017. Ce modèle ne prédit pas les ventes actuelles."
    )
    try:
        train = get_tables()["train"]
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Impossible de charger les données locales : {exc}")
        return

    manifest = read_manifest()
    stores_count = int(train["store_nbr"].nunique())
    families_count = int(train["family"].nunique())
    metrics = pd.DataFrame(manifest.get("metrics", []))
    baseline_score = None
    selected_score = None
    selected_model = manifest.get("selected_model", "À entraîner")
    improvement = None
    if not metrics.empty:
        means = metrics[metrics.cutoff == manifest["test_cutoff"]].groupby("model")["rmsle"].mean()
        baseline_score = means.get("seasonal_naive")
        selected_score = means.get(selected_model)
        if baseline_score and selected_score is not None:
            improvement = (baseline_score - selected_score) / baseline_score * 100

    columns = st.columns(4)
    columns[0].metric("Magasins", f"{stores_count}")
    columns[1].metric("Familles", f"{families_count}")
    columns[2].metric("Horizon", "16 jours")
    columns[3].metric("Modèle retenu", LABELS.get(selected_model, selected_model))
    score_columns = st.columns(3)
    score_columns[0].metric(
        "RMSLE du contrôle local",
        f"{selected_score:.4f}" if selected_score is not None else "À calculer",
    )
    score_columns[1].metric(
        "Baseline hebdomadaire",
        f"{baseline_score:.4f}" if baseline_score is not None else "À calculer",
    )
    score_columns[2].metric(
        "Réduction RMSLE vs baseline",
        f"{improvement:.1f} %" if improvement is not None else "À calculer",
    )
    st.caption("Contrôle du 31 juillet au 15 août 2017 · une erreur plus basse est préférable.")
    daily = train.groupby("date").sales.sum().tail(56)
    st.plotly_chart(px.line(x=daily.index, y=daily.values,
        labels={"x":"Date", "y":"Ventes"}, title="Activité des 54 magasins · huit dernières semaines"))
    if manifest.get("public_kaggle_score") is None:
        st.caption("Aucun score public Kaggle n'est enregistré.")
    if metrics.empty:
        st.warning(
            "Le modèle n'est pas encore entraîné. Depuis MyLittleMLLab, lance "
            "`python -m retailforecast.pipeline train`."
        )


def show_exploration() -> None:
    st.title("Explorer les ventes historiques")
    try:
        train = get_tables()["train"]
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Impossible de charger les données : {exc}")
        return
    left, right = st.columns(2)
    stores = sorted(train["store_nbr"].unique().tolist())
    families = sorted(train["family"].unique().tolist())
    store = left.selectbox("Magasin", stores)
    family = right.selectbox("Famille de produits", families)
    selected = train.loc[
        train["store_nbr"].eq(store) & train["family"].eq(family),
        ["date", "sales"],
    ].sort_values("date")
    period = st.date_input(
        "Période historique",
        value=(selected["date"].min().date(), selected["date"].max().date()),
        min_value=selected["date"].min().date(),
        max_value=selected["date"].max().date(),
    )
    if len(period) != 2:
        st.info("Sélectionnez aussi la date de fin.")
        return
    start, end = period
    filtered = selected.loc[
        selected["date"].between(pd.Timestamp(start), pd.Timestamp(end))
    ].copy()
    if filtered.empty:
        st.warning("Aucune ligne pour cette période.")
        return
    filtered["moyenne_28j"] = filtered.set_index("date").sales.rolling("28D").mean().to_numpy()
    chart = px.line(
        filtered.rename(columns={"sales":"Ventes", "moyenne_28j":"Moyenne sur 28 jours"}),
        x="date",
        y=["Ventes", "Moyenne sur 28 jours"],
        labels={"date": "Date", "value": "Ventes", "variable": "Série"},
        title=f"Magasin {store} — {family}",
    )
    st.plotly_chart(chart, width="stretch")
    weekly = filtered.groupby(filtered.date.dt.day_of_week).sales.mean().reindex(range(7))
    weekly.index = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    st.plotly_chart(px.bar(x=weekly.index, y=weekly.values, labels={"x":"Jour", "y":"Ventes moyennes"}))
    c1, c2, c3 = st.columns(3)
    c1.metric("Ventes totales", f"{filtered.sales.sum():,.0f}")
    c2.metric("Ventes moyennes / jour", f"{filtered.sales.mean():,.1f}")
    c3.metric("Part de jours à zéro", f"{filtered.sales.eq(0).mean():.1%}")


def show_forecast() -> None:
    st.title("Prévision historique sur 16 jours")
    st.warning(
        "Il s'agit du dernier horizon historique de la compétition (août 2017), "
        "pas d'une prévision actuelle."
    )
    try:
        tables = get_tables()
        future, _ = get_forecast_inputs()
        bundle = get_release()
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Prévision indisponible : {exc}")
        return

    store = st.selectbox("Magasin", sorted(tables["train"]["store_nbr"].unique()))
    family = st.selectbox("Famille", sorted(tables["train"]["family"].unique()))
    if st.button("Générer les prévisions", type="primary"):
        train = tables["train"]
        history = train.loc[(train.store_nbr == store) & (train.family == family)].tail(90)
        with st.spinner("Calcul des 16 journées…"):
            result = forecast_recursive(
                history.tail(28),
                future.loc[(future.store_nbr == store) & (future.family == family)],
                tables["stores"],
                tables["holidays"],
                model_name=bundle["model_name"],
                model=bundle["model"],
                category_levels=bundle["category_levels"],
                log_cap=bundle["log_cap"],
            )
        if len(result) != 16:
            raise ValueError("Horizon incomplet.")
        st.session_state.last = (store, family, history, result.sort_values("date"))
    if "last" in st.session_state and st.session_state.last[:2] == (store, family):
        _, _, history, selected_forecast = st.session_state.last
        historical_plot = history[["date", "sales"]].assign(serie="Historique")
        forecast_plot = selected_forecast[["date", "sales"]].assign(
            serie="Prévision"
        )
        chart = px.line(
            pd.concat([historical_plot, forecast_plot]),
            x="date",
            y="sales",
            color="serie",
            markers=True,
            labels={"date": "Date", "sales": "Ventes", "serie": ""},
            title=f"Magasin {store} — {family}",
        )
        st.plotly_chart(chart, width="stretch")
        peak = selected_forecast.loc[selected_forecast["sales"].idxmax()]
        c1, c2 = st.columns(2)
        c1.metric("Total prévisionnel", f"{selected_forecast.sales.sum():,.0f}")
        c2.metric(
            "Jour de plus forte demande",
            f"{peak['date'].date()} — {peak['sales']:,.0f}",
        )
        st.dataframe(
            selected_forecast[["date", "sales"]].rename(
                columns={"date": "Date", "sales": "Ventes prévues"}
            ),
            width="stretch",
            hide_index=True,
        )
        show_peaks(selected_forecast)
        csv = selected_forecast[
            ["id", "date", "store_nbr", "family", "sales"]
        ].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Télécharger les prévisions CSV",
            data=csv,
            file_name=f"previsions_magasin_{store}.csv",
            mime="text/csv",
        )


def show_comparison() -> None:
    st.title("Comparer les modèles")
    manifest = read_manifest()
    metrics = pd.DataFrame(manifest.get("metrics", []))
    if metrics.empty:
        st.info("Lance d'abord le backtest local pour afficher les scores réels.")
        return
    st.write("La référence répète la semaine, avec le risque de répéter un pic. Ridge est une régression linéaire rapide mais peu flexible. Le boosting combine des arbres successifs pour capter des interactions, au prix d’un calcul supplémentaire et d’un risque de surapprentissage.")
    st.success(f"Choix sur les deux premières fenêtres selon la RMSLE et la stabilité : {LABELS[manifest['selected_model']]}. La dernière colonne datée sert au contrôle local.")
    metrics["model"] = metrics.model.replace(LABELS)
    table = metrics.pivot(index="model", columns="cutoff", values="rmsle")
    table["RMSLE moyenne"] = table[manifest["validation_cutoffs"]].mean(axis=1)
    table.index.name = "Modèle"
    st.dataframe(table.sort_values("RMSLE moyenne"), width="stretch")
    chart = px.bar(
        metrics,
        x="model",
        y="rmsle",
        color="cutoff",
        barmode="group",
        labels={"model": "Modèle", "cutoff":"Clôture", "rmsle": "RMSLE (plus bas = mieux)"},
        title="Backtests temporels de 16 jours",
    )
    st.plotly_chart(chart, width="stretch")
    st.caption(
        "Les scores sont locaux. Ils ne sont ni un pourcentage de précision "
        "ni un score Kaggle public."
    )

    prediction_path = PROJECT_ROOT / "reports" / "backtest_predictions.csv"
    if prediction_path.is_file():
        predictions = pd.read_csv(prediction_path, parse_dates=["date"])
        predictions["erreur_log"] = (
            np.log1p(predictions["actual"]) - np.log1p(predictions["sales"])
        )
        selected_model = manifest.get("selected_model")
        selected = predictions.loc[predictions["model"].eq(selected_model)]
        if not selected.empty:
            fig = px.scatter(
                selected.sample(min(5000, len(selected)), random_state=42),
                x="actual",
                y="sales",
                color="family",
                labels={"actual": "Ventes réelles", "sales": "Ventes prévues"},
                title="Réel contre prévision — échantillon des trois fenêtres",
            )
            st.plotly_chart(fig, width="stretch")
            by_family = selected.assign(
                erreur_absolue_log=selected["erreur_log"].abs()
            ).groupby("family")["erreur_absolue_log"].mean().nlargest(10)
            st.subheader("Familles avec les plus grandes erreurs logarithmiques")
            st.dataframe(
                by_family.rename("Erreur log moyenne").reset_index(),
                width="stretch",
                hide_index=True,
            )


def show_promotions() -> None:
    st.title("Promotions et ventes")
    try:
        train = get_tables()["train"]
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Impossible de charger les données : {exc}")
        return
    summary = (
        train.groupby(train["onpromotion"].gt(0).rename("Promotion"))["sales"]
        .agg(["size", "mean", "median"])
        .rename(index={False: "Sans promotion", True: "Avec promotion"})
    )
    summary.columns = ["Observations", "Moyenne", "Médiane"]
    st.dataframe(summary, width="stretch")
    st.warning(
        "Les différences observées ne prouvent pas un effet causal : les familles, "
        "magasins et dates peuvent différer entre lignes avec et sans promotion."
    )
    st.caption(
        "Les transactions futures sont exclues des prédictions, car elles ne sont "
        "pas connues à l'avance. Aucune simulation de causalité n'est présentée."
    )


def show_methodology() -> None:
    st.title("QUID et méthodologie")
    path = PROJECT_ROOT / "docs" / "QUID.md"
    if path.is_file():
        st.markdown(path.read_text(encoding="utf-8"))
    else:
        st.info("Le document docs/QUID.md sera disponible après l'audit initial.")
    st.subheader("Comparaison locale")
    manifest = read_manifest()
    if manifest:
        st.write(
            f"Modèle retenu : **{LABELS[manifest['selected_model']]}**. "
            f"Validation sur des fenêtres chronologiques de "
            f"{manifest['horizon_days']} jours."
        )
    st.write(
        "Les ventes futures réelles ne servent jamais à calculer les lags "
        "pendant la prévision : après le premier jour, le modèle réutilise ses "
        "propres prédictions."
    )


def show_limits() -> None:
    st.title("Limites et aide à la décision")
    if "last" in st.session_state:
        store, family, _, result = st.session_state.last
        st.subheader(f"Dernière prévision · magasin {store} · {family}")
        show_peaks(result)
    else:
        st.info("Générez une prévision pour consulter les jours à surveiller.")
    path = PROJECT_ROOT / "docs" / "LIMITES.md"
    if path.is_file():
        st.markdown(path.read_text(encoding="utf-8"))
    st.info(
        "Les prévisions seules ne suffisent pas à calculer un réapprovisionnement : "
        "les stocks, délais fournisseurs, coûts et contraintes logistiques manquent."
    )


LABELS = {"hist_gradient_boosting":"Boosting 60", "boost_100":"Boosting 100",
          "ridge":"Ridge", "seasonal_naive":"Semaine répétée"}


def show_peaks(result):
    if result.sales.nunique() == 1:
        st.info("Demande prévue constante, aucun pic distinct.")
        return
    dates = result.nlargest(3, "sales").date.dt.strftime("%d/%m")
    st.info("Trois jours à examiner avec l’équipe : " + " · ".join(dates))


st.sidebar.title("RetailForecast AI")
st.sidebar.caption("Favorita • Démonstration historique 2017")
page = st.sidebar.radio(
    "Navigation",
    [
        "Tableau de bord",
        "Exploration des ventes",
        "Prévisions",
        "Comparaison des modèles",
        "Promotions",
        "QUID et méthodologie",
        "Limites et aide à la décision",
    ],
)

try:
    {"Tableau de bord": show_dashboard, "Exploration des ventes": show_exploration,
     "Prévisions": show_forecast, "Comparaison des modèles": show_comparison,
     "Promotions": show_promotions, "QUID et méthodologie": show_methodology,
     "Limites et aide à la décision": show_limits}[page]()
except (OSError, ValueError, KeyError, EOFError) as exc:
    st.error(f"Vérifiez les CSV et relancez l’entraînement si nécessaire. Détail : {exc}")
