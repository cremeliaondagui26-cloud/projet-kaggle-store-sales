"""Mesures descriptives séparées de l'apprentissage."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .pipeline import REPORT_DIR, load_forecast_inputs, load_training_tables, _holiday_store_rows


def explore():
    tables = load_training_tables()
    tables["test"], tables["sample"] = load_forecast_inputs()
    for name, frame in tables.items():
        print(name, len(frame), frame.isna().sum().sum(), frame.duplicated().sum())
    t = tables["train"]
    print(t.date.min(), t.date.max(), t.store_nbr.nunique(), t.family.nunique(),
          t.groupby("date").size().describe(), tables["test"].date.describe())
    daily = t.groupby("date").sales.sum().asfreq("D")
    print("trous", daily[daily.isna()].index, "autocorr", [daily.autocorr(i) for i in (1,7,14)])
    print(daily.groupby(daily.index.year).mean(), daily.groupby(daily.index.day_of_week).mean())
    print(t.sales.describe(percentiles=[.99,.999]), t.sales.eq(0).mean())
    print(t.groupby(t.onpromotion.gt(0)).sales.agg(["mean","median","size"]))
    for col in ("store_nbr","family"):
        means = t.groupby(col).sales.mean()
        print(means.idxmin(), means.min(), means.idxmax(), means.max())
    print("paie",daily.groupby((daily.index.day==15)|daily.index.is_month_end).mean())
    print("séisme",daily["2016-04-02":"2016-04-15"].mean(),daily["2016-04-16":"2016-04-29"].mean())
    print("pétrole",daily.corr(tables["oil"].set_index("date").dcoilwtico))
    h = tables["holidays"]
    print(h.groupby(["type","transferred"]).size())
    days = t.groupby(["date","store_nbr"],as_index=False).sales.sum()
    events = _holiday_store_rows(h,tables["stores"])
    print(days.merge(events,how="left",validate="1:1").groupby("is_holiday",dropna=False).sales.mean())
    fig, axes = plt.subplots(1,2,figsize=(11,4),layout="constrained")
    daily.rolling(28,min_periods=25).mean().plot(ax=axes[0],color="#087c78",title="Ventes quotidiennes • moyenne sur 28 jours")
    axes[0].set_xlabel("")
    axes[1].bar(["Lun","Mar","Mer","Jeu","Ven","Sam","Dim"],daily.groupby(daily.index.day_of_week).mean()/1000,color="#087c78")
    axes[1].set_title("Moyenne quotidienne en milliers")
    save(fig,"rythmes")


def save(fig,name):
    folder = REPORT_DIR / "figures"
    folder.mkdir(parents=True,exist_ok=True)
    fig.savefig(folder / f"{name}.png",dpi=150)
    plt.close(fig)


def diagnose():
    scores = pd.read_csv(REPORT_DIR/"model_comparison.csv")
    from .pipeline import select_model
    model = select_model(scores)
    rows = pd.read_csv(REPORT_DIR/"backtest_predictions.csv")
    test = rows[(rows.model==model)&(rows.cutoff==scores.cutoff.max())].copy()
    test["res"] = np.log1p(test.actual)-np.log1p(test.sales)
    test["square"] = test.res**2
    print(model, test.res.mean(),test.actual.sum(),test.sales.sum())
    fig, axes = plt.subplots(1,2,figsize=(11,4),layout="constrained")
    scores.pivot(index="model",columns="cutoff",values="rmsle").T.plot.bar(ax=axes[0],rot=0,title="RMSLE par date de clôture",xlabel="")
    test.groupby("date")[["actual","sales"]].sum().rename(columns={"actual":"Réel","sales":"Prévu"}).plot(ax=axes[1],rot=30,title="Ventes totales • contrôle local",xlabel="")
    save(fig,"scores")
    fig, axes = plt.subplots(2,2,figsize=(12,8),layout="constrained")
    axes[0,0].hist(test.res,bins=100,color="#087c78")
    axes[0,0].set_title("Effectifs • log(1 + réel) moins log(1 + prévu)")
    for ax,key,title in zip(axes.flat[1:],["date","family","store_nbr"],["Jour","Famille","Magasin"]):
        errors = np.sqrt(test.groupby(key).square.mean())
        print(errors.nlargest(5))
        values = errors if key=="date" else errors.nlargest(10)
        values.plot.barh(ax=ax,color="#087c78",title=title+" • RMSLE",ylabel="")
    save(fig,"erreurs")


if __name__ == "__main__":
    explore()
    diagnose()
