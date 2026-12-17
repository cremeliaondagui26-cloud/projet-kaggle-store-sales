"""Interface française. L'entraînement reste hors des interactions."""

import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from src.data import ROOT, REPORT, MODEL, read
from src.service import series, generate, export, load_model
from src.forecast import BASE, OPTIONS
from src.report import TRAITS

st.set_page_config(page_title="RetailForecast AI", layout="wide")
PAGES = [
    "Tableau de bord",
    "Exploration",
    "Prévisions",
    "Comparaison",
    "Promotions",
    "QUID et méthode",
    "Aide à la décision",
]
TEAL = "#00746C"
BLUE = "#234A76"
ORANGE = "#BB5325"


@st.cache_resource(max_entries=1)
def assets(stamp):
    return (
        read("train"),
        read("test"),
        load_model(),
        pd.read_csv(REPORT / "scores.csv", index_col=0),
    )


def number(v):
    return f"{v:,.0f}".replace(",", " ")


def metrics(items):
    for column, (label, value) in zip(st.columns(len(items)), items):
        column.metric(label, value, border=True)


def chart(traces, title):
    fig = go.Figure(traces)
    fig.update_layout(
        height=355,
        title=title,
        margin=dict(t=55, l=12, b=10, r=12),
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.18),
        separators=", ",
        font_color="#142F46",
    )
    fig.update_yaxes(rangemode="tozero", gridcolor="#DFE8ED")
    if traces[0].type == "scatter":
        fig.update_xaxes(tickformat="%d/%m/%y", hoverformat="%d/%m/%Y", nticks=5)
    st.plotly_chart(
        fig, width="stretch", config={"displayModeBar": False, "locale": "fr"}
    )


def line(df, name, color):
    return go.Scatter(
        x=df.date,
        y=df.sales,
        name=name,
        mode="lines",
        line=dict(color=color, width=2.5),
    )


def peaks(q):
    if q.sales.max() == q.sales.min():
        st.info("Volumes constants sur la période. Aucun pic distinct.")
        return
    top = q.nlargest(3, "sales")
    st.write("**Trois journées à vérifier**")
    st.write(
        " · ".join(f"{r.date:%d/%m} — {number(r.sales)}" for r in top.itertuples())
    )
    st.caption("Classement des volumes prévus, sans estimation du risque de rupture.")


def main():
    st.sidebar.title("RetailForecast AI")
    st.sidebar.caption("Anticiper les ventes pour mieux décider.")
    page = st.sidebar.radio("Navigation", PAGES, key="page")
    st.caption(
        "FAVORITA   /   ÉQUATEUR     •     DÉMONSTRATION HISTORIQUE     •     16 – 31 AOÛT 2017"
    )
    st.title(page)
    train, test, model, s = assets(MODEL.stat().st_mtime_ns)
    best = s.loc[model[0]]
    base = s.loc[BASE]
    st.sidebar.divider()
    if page in [PAGES[i] for i in [1, 2, 4, 6]]:
        stores = sorted(map(int, test.store_nbr.unique()))
        families = sorted(test.family.unique())
        store = st.sidebar.selectbox(
            "Magasin", stores, index=stores.index(44), key="store"
        )
        family = st.sidebar.selectbox(
            "Famille", families, index=families.index("BEVERAGES"), key="family"
        )
        h = series(train, store, family)
        plan = series(test, store, family)
        st.subheader(f"Magasin {store}  ·  {family}")
    if page == PAGES[0]:
        st.write(
            "Préparez les réceptions en repérant les journées de forte demande par rayon."
        )
        metrics(
            [
                ("Magasins", test.store_nbr.nunique()),
                ("Familles", test.family.nunique()),
                ("Horizon", "16 jours"),
                ("Modèle", model[0]),
            ]
        )
        st.subheader("Le modèle face à la semaine répétée")
        metrics(
            [
                ("RMSLE du test local", f"{best.test:.4f}"),
                ("Référence", f"{base.test:.4f}"),
                ("Réduction de l’erreur", f"{1-best.test/base.test:.1%}"),
            ]
        )
        st.caption(
            "Plus la RMSLE est faible, mieux c’est. Test du 31 juillet au 15 août, distinct de Kaggle."
        )
        e = (
            pd.read_csv(REPORT / "erreurs.csv", parse_dates=["date"])
            .groupby("date", as_index=False)[["sales", "prediction"]]
            .sum()
        )
        chart(
            [
                line(e, "Réel", BLUE),
                line(
                    e[["date", "prediction"]].rename(columns={"prediction": "sales"}),
                    "Prévu",
                    ORANGE,
                ),
            ],
            "Volumes du réseau pendant le test local",
        )
        st.button(
            "Préparer une prévision",
            on_click=lambda: st.session_state.update(page=PAGES[2]),
            type="primary",
        )
    elif page == PAGES[1]:
        span = st.date_input(
            "Période historique",
            (h.date.max().date() - pd.Timedelta(days=89), h.date.max().date()),
            min_value=h.date.min().date(),
            max_value=h.date.max().date(),
            format="DD/MM/YYYY",
        )
        if len(span) != 2:
            return st.info("Sélectionnez aussi la date de fin.")
        frame = h[h.date.between(*map(pd.Timestamp, span))]
        if frame.empty:
            return st.warning("Aucune observation pour cette période.")
        metrics(
            [
                ("Volume", number(frame.sales.sum())),
                ("Moyenne quotidienne", number(frame.sales.mean())),
                ("Jours observés", len(frame)),
            ]
        )
        smooth = frame.set_index("date").sales.rolling("28D").mean().reset_index()
        chart(
            [line(frame, "Ventes", BLUE), line(smooth, "Moyenne sur 28 jours", ORANGE)],
            "Historique du rayon",
        )
        chart(
            [
                go.Bar(
                    x=["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"],
                    y=frame.groupby(frame.date.dt.day_of_week)
                    .sales.mean()
                    .reindex(range(7)),
                    marker_color=TEAL,
                )
            ],
            "Volume moyen par jour de semaine",
        )
    elif page == PAGES[2]:
        st.write(
            "Le calcul utilise les ventes connues au 15 août et les promotions prévues."
        )
        if st.button("Générer les prévisions", type="primary", key="run"):
            st.session_state.result = (store, family, generate(model, h, plan))
        result = st.session_state.get("result")
        if result is None or result[:2] != (store, family):
            return
        q = result[2]
        metrics(
            [
                ("Total sur 16 jours", number(q.sales.sum())),
                ("Moyenne par jour", number(q.sales.mean())),
                ("Maximum", number(q.sales.max())),
            ]
        )
        chart(
            [line(h.tail(42), "Observé", BLUE), line(q, "Prévu", ORANGE)],
            "Historique et prévision quotidienne",
        )
        peaks(q)
        st.download_button(
            "Exporter les 16 jours en CSV",
            export(q),
            f"ventes_{store}_{family}.csv",
            "text/csv",
        )
        st.dataframe(
            q.assign(date=q.date.dt.strftime("%d/%m"), sales=q.sales.round(1))[
                ["date", "onpromotion", "sales"]
            ].rename(
                columns={
                    "date": "Date",
                    "sales": "Volume prévu",
                    "onpromotion": "En promo",
                }
            ),
            hide_index=True,
        )
    elif page == PAGES[3]:
        st.write(
            f"{model[0]} a été retenu sur trois périodes de validation. Le test local reste hors sélection."
        )
        chart(
            [
                go.Bar(x=s.index, y=s[k], name=label, marker_color=c)
                for k, label, c in [
                    ("validation", "Validation", TEAL),
                    ("test", "Test local", ORANGE),
                ]
            ],
            "RMSLE · plus bas = mieux",
        )
        view = s[["famille", "validation", "test", "secondes"]].round(5).copy()
        view.columns = ["Famille", "Validation", "Test local", "Entraînement (s)"]
        view["Atout"], view["Limite"] = zip(*(TRAITS[OPTIONS[k]] for k in s.index))
        st.dataframe(view)
        st.caption(
            "Boost 31 obtient le meilleur test mais une validation plus variable. Le choix reste celui fixé avant ce test."
        )
    elif page == PAGES[4]:
        avg = h.groupby(h.onpromotion.gt(0)).sales.mean().reindex([False, True])
        chart(
            [
                go.Bar(
                    x=["Sans promotion", "Avec promotion"],
                    y=avg,
                    marker_color=[BLUE, TEAL],
                )
            ],
            "Volume moyen par jour observé",
        )
        st.caption(
            "Une barre manquante indique un groupe absent. Les périodes et produits diffèrent. Aucune causalité démontrée."
        )
        if model[1] is not None and h.onpromotion.max() > 0:
            n = st.slider(
                "Articles en promotion chaque jour du scénario",
                0,
                int(h.onpromotion.max()),
                0,
            )
            q = generate(model, h, plan)
            alt = generate(model, h, plan, n)
            chart(
                [line(q, "Plan initial", BLUE), line(alt, "Scénario", ORANGE)],
                "Simulation à historique identique",
            )
            st.write(
                f"Écart simulé sur 16 jours : {number(alt.sales.sum()-q.sales.sum())}. La disponibilité des articles reste à vérifier."
            )
    elif page == PAGES[5]:
        st.markdown((ROOT / "docs/QUID.md").read_text(encoding="utf8"))
        st.write(
            "Les validations commencent les 13 et 29 juin et le 15 juillet 2017. Pour chaque horizon, les moyennes utilisent seulement les huit semaines antérieures au départ."
        )
    else:
        peaks(generate(model, h, plan))
        st.markdown((ROOT / "docs/LIMITES.md").read_text(encoding="utf8"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, EOFError) as error:
        st.error(
            "Calcul interrompu. Vérifiez les sept CSV puis relancez python -m src.train depuis la racine."
        )
        st.caption(str(error))
