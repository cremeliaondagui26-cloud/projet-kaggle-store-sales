from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "MyLittleMLLab/data/ma_competition"
REPORT = ROOT / "reports"
MODEL = ROOT / "models/final.joblib"
SUB = ROOT / "submissions/submission.csv"
H = 16
KEY = ["store_nbr", "family"]
GRAIN = ["date", *KEY]


def read(name):
    df = pd.read_csv(DATA / f"{name}.csv", dtype={"family": "category"})
    if "date" in df:
        df["date"] = pd.to_datetime(df.date)
    return df


def load():
    train, test = read("train"), read("test")
    for frame in (train, test):
        if (
            frame.duplicated(GRAIN).any()
            or frame.isna().any().any()
            or not frame.id.is_unique
        ):
            raise ValueError("Clé dupliquée ou donnée absente")
        if not frame.groupby("date").size().eq(1782).all():
            raise ValueError("Grille incomplète")
    if not (
        train.store_nbr.nunique() == 54
        and train.family.nunique() == 33
        and train[KEY].drop_duplicates().shape[0] == 1782
    ):
        raise ValueError("Périmètre inattendu")
    if not train.date.max() == pd.Timestamp("2017-08-15") or not pd.DatetimeIndex(
        test.date.unique()
    ).equals(pd.date_range("2017-08-16", periods=H)):
        raise ValueError("Horizon incorrect")
    if not test.id.equals(read("sample_submission").id) or not train.sales.ge(0).all():
        raise ValueError("Identifiants ou ventes invalides")
    return train, test


def validate(sub, test):
    if (
        list(sub) != ["id", "sales"]
        or not sub.id.equals(test.id)
        or len(sub) != 28512
        or not sub.id.is_unique
    ):
        raise ValueError("Format ou ordre incorrect")
    if not np.isfinite(sub.sales).all() or sub.sales.min() < 0 or sub.sales.max() == 0:
        raise ValueError("Prévisions invalides")
