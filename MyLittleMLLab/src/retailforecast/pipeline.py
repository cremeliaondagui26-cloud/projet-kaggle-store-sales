from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_log_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "ma_competition"
MODEL_DIR = PROJECT_ROOT / "models" / "retailforecast"
REPORT_DIR = PROJECT_ROOT / "reports"
KEYS = ["date", "store_nbr", "family"]
SERIES_KEYS = ["store_nbr", "family"]
CAT_FEATURES = [
    "store_nbr",
    "family",
    "city",
    "state",
    "store_type",
    "cluster",
    "day_of_week",
    "month",
]
FEATURES = CAT_FEATURES + [
    "year",
    "day_of_month",
    "day_of_year_sin",
    "day_of_year_cos",
    "is_weekend",
    "is_month_end",
    "is_payday",
    "is_holiday",
    "onpromotion",
    "lag_1",
    "lag_7",
    "lag_14",
    "lag_28",
    "rolling_mean_7",
    "rolling_mean_28",
]
DEFAULT_CUTOFFS = ["2017-06-28", "2017-07-14", "2017-07-30"]
HORIZON = 16
TRAIN_WINDOW_DAYS = 365
MODEL_NAMES = ("ridge", "hist_gradient_boosting", "boost_100")


def _read_csv(path: Path, **kwargs: Any) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Fichier requis introuvable : {path}")
    return pd.read_csv(path, **kwargs)


def validate_training_data(train: pd.DataFrame) -> pd.DataFrame:
    required = {"id", "date", "store_nbr", "family", "sales", "onpromotion"}
    if set(train.columns) != required:
        raise ValueError(f"Colonnes train inattendues : {sorted(train.columns)}")
    frame = train.copy()
    if train.empty or train.isna().any().any() or (train["onpromotion"] < 0).any():
        raise ValueError("Historique vide, incomplet ou promotion négative.")
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    if frame[["id", "date", "store_nbr", "family", "sales"]].isna().any().any():
        raise ValueError("Valeur manquante dans les clés ou la cible de train.")
    if frame["id"].duplicated().any() or frame.duplicated(KEYS).any():
        raise ValueError("Identifiant ou série-date dupliqué dans train.")
    if not np.isfinite(frame["sales"].to_numpy(dtype=float)).all():
        raise ValueError("La cible sales contient une valeur non finie.")
    if (frame["sales"] < 0).any():
        raise ValueError("RMSLE exige des ventes non négatives.")
    frame["onpromotion"] = pd.to_numeric(frame["onpromotion"], errors="raise").fillna(0)
    return frame.sort_values(KEYS, kind="mergesort").reset_index(drop=True)


def load_training_tables(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Charge train et les annexes, sans lire le fichier Kaggle de prédiction."""
    data_dir = Path(data_dir)
    train = validate_training_data(
        _read_csv(data_dir / "train.csv", parse_dates=["date"])
    )
    stores = _read_csv(data_dir / "stores.csv")
    oil = _read_csv(data_dir / "oil.csv", parse_dates=["date"])
    holidays = _read_csv(data_dir / "holidays_events.csv", parse_dates=["date"])
    transactions = _read_csv(data_dir / "transactions.csv", parse_dates=["date"])
    if stores["store_nbr"].duplicated().any():
        raise ValueError("stores.csv contient plusieurs lignes par magasin.")
    return {
        "train": train,
        "stores": stores,
        "oil": oil,
        "holidays": holidays,
        "transactions": transactions,
    }


def load_forecast_inputs(
    data_dir: Path = DATA_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Charge le test uniquement pour vérifier/préparer la prévision finale."""
    data_dir = Path(data_dir)
    future = _read_csv(data_dir / "test.csv", parse_dates=["date"])
    sample = _read_csv(data_dir / "sample_submission.csv")
    required = {"id", "date", "store_nbr", "family", "onpromotion"}
    if set(future.columns) != required or future["id"].duplicated().any():
        raise ValueError("Schéma ou identifiants invalides dans test.")
    if list(sample.columns) != ["id", "sales"]:
        raise ValueError("Le format attendu de sample_submission est id,sales.")
    if not sample["id"].equals(future["id"]):
        raise ValueError("Les identifiants du sample ne suivent pas l'ordre de test.")
    future["date"] = pd.to_datetime(future["date"], errors="raise")
    if future[["date", "store_nbr", "family", "onpromotion"]].isna().any().any() or (future["onpromotion"] < 0).any():
        raise ValueError("Clé ou promotion future invalide.")
    if future[["date", "store_nbr", "family", "onpromotion"]].isna().any().any():
        raise ValueError("Valeur manquante dans les variables futures.")
    if future.duplicated(KEYS).any():
        raise ValueError("Série-date dupliqué dans test.")
    return future, sample


def _holiday_store_rows(
    holidays: pd.DataFrame, stores: pd.DataFrame
) -> pd.DataFrame:
    events = holidays.copy()
    events["date"] = pd.to_datetime(events["date"], errors="raise")
    transferred = events["transferred"]
    if not pd.api.types.is_bool_dtype(transferred):
        transferred = transferred.astype(str).str.lower().isin(["true", "1", "yes"])
    events = events.loc[~transferred & ~events["type"].isin(["Work Day", "Event"])]
    matches: list[pd.DataFrame] = []

    national = events.loc[events["locale"].eq("National"), ["date"]].drop_duplicates()
    if not national.empty:
        national["_join"] = 1
        store_keys = stores[["store_nbr"]].drop_duplicates().assign(_join=1)
        matches.append(
            national.merge(store_keys, on="_join", validate="many_to_many")[
                ["date", "store_nbr"]
            ]
        )

    for locale, store_column in (("Regional", "state"), ("Local", "city")):
        selected = events.loc[
            events["locale"].eq(locale), ["date", "locale_name"]
        ].drop_duplicates()
        if not selected.empty:
            matches.append(
                selected.merge(
                    stores[["store_nbr", store_column]].drop_duplicates(),
                    left_on="locale_name",
                    right_on=store_column,
                    how="inner",
                )[["date", "store_nbr"]]
            )

    if not matches:
        return pd.DataFrame(columns=["date", "store_nbr", "is_holiday"])
    result = pd.concat(matches, ignore_index=True).drop_duplicates()
    result["is_holiday"] = np.int8(1)
    return result


def _add_calendar_features(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    dates = pd.to_datetime(result["date"])
    day_of_year = dates.dt.day_of_year.to_numpy(dtype=float)
    result["day_of_week"] = dates.dt.day_of_week.astype("int8")
    result["month"] = dates.dt.month.astype("int8")
    result["year"] = dates.dt.year.astype("int16")
    result["day_of_month"] = dates.dt.day.astype("int8")
    result["day_of_year_sin"] = np.sin(2 * np.pi * day_of_year / 365.25).astype(
        "float32"
    )
    result["day_of_year_cos"] = np.cos(2 * np.pi * day_of_year / 365.25).astype(
        "float32"
    )
    result["is_weekend"] = dates.dt.day_of_week.isin([5, 6]).astype("int8")
    result["is_month_end"] = dates.dt.is_month_end.astype("int8")
    result["is_payday"] = (
        dates.dt.day.eq(15) | dates.dt.is_month_end
    ).astype("int8")
    return result


def _attach_store_features(
    frame: pd.DataFrame,
    stores: pd.DataFrame,
    holiday_rows: pd.DataFrame,
) -> pd.DataFrame:
    result = frame.merge(
        stores[["store_nbr", "city", "state", "type", "cluster"]],
        on="store_nbr",
        how="left",
        validate="many_to_one",
    ).rename(columns={"type": "store_type"})
    if result[["city", "state", "store_type", "cluster"]].isna().any().any():
        raise ValueError("Attribut magasin manquant après la jointure.")
    result = result.merge(
        holiday_rows,
        on=["date", "store_nbr"],
        how="left",
        validate="many_to_one",
    )
    result["is_holiday"] = result["is_holiday"].fillna(0).astype("int8")
    return _add_calendar_features(result)


def build_training_features(
    train: pd.DataFrame,
    stores: pd.DataFrame,
    holidays: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, list[Any]]]:
    """Crée des variables causales : les lags n'utilisent que des jours antérieurs."""
    train = validate_training_data(train)
    dates = pd.date_range(train["date"].min(), train["date"].max(), freq="D")
    store_ids = sorted(train["store_nbr"].unique().tolist())
    families = sorted(train["family"].astype(str).unique().tolist())
    full_index = pd.MultiIndex.from_product(
        [dates, store_ids, families], names=KEYS
    )
    observed = train.set_index(KEYS)[["sales", "onpromotion"]]
    panel = observed.reindex(full_index).reset_index()
    panel["observed"] = panel["sales"].notna()
    panel["sales"] = panel["sales"].fillna(0).astype("float32")
    panel["onpromotion"] = panel["onpromotion"].fillna(0).astype("float32")
    panel = panel.sort_values(
        ["store_nbr", "family", "date"], kind="mergesort"
    ).reset_index(drop=True)
    holiday_rows = _holiday_store_rows(holidays, stores)
    panel = _attach_store_features(panel, stores, holiday_rows)

    groups = panel.groupby(SERIES_KEYS, sort=False, observed=True)["sales"]
    for lag in (1, 7, 14, 28):
        panel[f"lag_{lag}"] = groups.shift(lag).astype("float32")
    for window in (7, 28):
        panel[f"rolling_mean_{window}"] = groups.transform(
            lambda values: values.shift(1).rolling(
                window=window, min_periods=window
            ).mean()
        ).astype("float32")

    for column in CAT_FEATURES:
        panel[column] = panel[column].astype("category")
    category_levels = {
        column: panel[column].cat.categories.tolist() for column in CAT_FEATURES
    }
    panel = panel.dropna(subset=["lag_28", "rolling_mean_28"]).reset_index(drop=True)
    return panel.loc[panel["observed"], ["date", "sales", *FEATURES]], category_levels


def _estimator(name: str, seed: int = 42):
    if name in ("hist_gradient_boosting", "boost_100"):
        return HistGradientBoostingRegressor(
            categorical_features="from_dtype",
            learning_rate=0.08,
            max_iter=100 if name == "boost_100" else 60,
            max_leaf_nodes=31,
            l2_regularization=1.0,
            early_stopping=False,
            random_state=seed,
        )
    if name == "ridge":
        numeric_features = [name for name in FEATURES if name not in CAT_FEATURES]
        preprocessing = ColumnTransformer(
            [
                (
                    "categorical",
                    OneHotEncoder(handle_unknown="ignore", min_frequency=5),
                    CAT_FEATURES,
                ),
                ("numeric", StandardScaler(), numeric_features),
            ],
            sparse_threshold=1.0,
        )
        return make_pipeline(preprocessing, Ridge(alpha=10.0, solver="lsqr"))
    raise ValueError(f"Modèle inconnu : {name}")


def _fit_candidate(
    name: str,
    rows: pd.DataFrame,
    cutoff: pd.Timestamp,
    seed: int = 42,
):
    start = cutoff - pd.Timedelta(days=TRAIN_WINDOW_DAYS - 1)
    selected = rows.loc[rows["date"].between(start, cutoff)]
    if len(selected) < 1000:
        raise ValueError("Pas assez de lignes pour entraîner le modèle.")
    model = _estimator(name, seed)
    timer = time.perf_counter()
    log_target = np.log1p(selected["sales"].to_numpy())
    model.fit(selected[FEATURES], log_target)
    return model, time.perf_counter() - timer, int(len(selected)), float(log_target.max())


def _rmsle(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if actual.shape != predicted.shape or not np.isfinite(predicted).all():
        raise ValueError("Forme ou valeurs prédites invalides.")
    if (actual < 0).any() or (predicted < 0).any():
        raise ValueError("La RMSLE exige des ventes non négatives.")
    return float(np.sqrt(mean_squared_log_error(actual, predicted)))


def _feature_row(
    date: pd.Timestamp,
    series: pd.DataFrame,
    onpromotion: np.ndarray,
    history_matrix: np.ndarray,
    stores: pd.DataFrame,
    holiday_rows: pd.DataFrame,
    category_levels: dict[str, list[Any]],
) -> pd.DataFrame:
    rows = series.copy()
    rows["date"] = date
    rows["onpromotion"] = onpromotion
    rows["lag_1"] = history_matrix[-1]
    rows["lag_7"] = history_matrix[-7]
    rows["lag_14"] = history_matrix[-14]
    rows["lag_28"] = history_matrix[-28]
    rows["rolling_mean_7"] = history_matrix[-7:].mean(axis=0)
    rows["rolling_mean_28"] = history_matrix[-28:].mean(axis=0)
    rows = _attach_store_features(rows, stores, holiday_rows)
    for column in CAT_FEATURES:
        rows[column] = pd.Categorical(
            rows[column], categories=category_levels[column]
        )
    return rows[FEATURES]


def forecast_recursive(
    history: pd.DataFrame,
    future: pd.DataFrame,
    stores: pd.DataFrame,
    holidays: pd.DataFrame,
    model_name: str,
    model=None,
    category_levels: dict[str, list[Any]] | None = None,
    log_cap: float | None = None,
) -> pd.DataFrame:
    """Prévoit jour par jour ; les jours futurs réutilisent uniquement des prédictions."""
    history = validate_training_data(history)
    required = {"date", "store_nbr", "family", "onpromotion"}
    if not required.issubset(future.columns):
        raise ValueError(f"Variables futures manquantes : {sorted(required-set(future))}")
    future = future.copy()
    future["date"] = pd.to_datetime(future["date"], errors="raise")
    if future[["date", "store_nbr", "family", "onpromotion"]].isna().any().any() or (future["onpromotion"] < 0).any():
        raise ValueError("Clé ou promotion future invalide.")
    if future.duplicated(KEYS).any():
        raise ValueError("Une ligne future par magasin, famille et date est attendue.")
    if model_name != "seasonal_naive" and model is None:
        raise ValueError("Le modèle entraîné est requis pour cette prévision.")
    if model_name != "seasonal_naive":
        if category_levels is None:
            raise ValueError("Les catégories d'entraînement sont requises.")
        if log_cap is None or not np.isfinite(log_cap) or log_cap < 0:
            raise ValueError("La borne du modèle en échelle logarithmique est requise.")

    series = (
        history[SERIES_KEYS]
        .drop_duplicates()
        .sort_values(SERIES_KEYS, kind="mergesort")
        .reset_index(drop=True)
    )
    series_index = pd.MultiIndex.from_frame(series[SERIES_KEYS])
    future_series = (
        future[SERIES_KEYS]
        .drop_duplicates()
        .sort_values(SERIES_KEYS, kind="mergesort")
        .reset_index(drop=True)
    )
    if not series.equals(future_series):
        raise ValueError("Les séries futures ne correspondent pas à l'historique.")
    history_dates = pd.date_range(history["date"].min(), history["date"].max())
    pivot = history.pivot_table(
        index="date", columns=SERIES_KEYS, values="sales", aggfunc="sum"
    )
    pivot = pivot.reindex(index=history_dates, columns=series_index).fillna(0)
    matrix = pivot.to_numpy(dtype=np.float32, copy=True)
    if len(matrix) < 28:
        raise ValueError("Il faut au moins 28 jours d'historique.")
    future_dates = pd.DatetimeIndex(sorted(future["date"].unique()))
    expected_dates = pd.date_range(future_dates.min(), future_dates.max())
    if future_dates.empty or future_dates.min() != history["date"].max() + pd.Timedelta(days=1):
        raise ValueError("Le futur doit commencer au lendemain de la clôture.")
    if not future_dates.equals(expected_dates):
        raise ValueError("Les dates futures doivent être quotidiennes et continues.")
    holiday_rows = _holiday_store_rows(holidays, stores)
    outputs = []

    for date in future_dates:
        day = future.loc[future["date"].eq(date), SERIES_KEYS + ["onpromotion"]]
        day = day.set_index(SERIES_KEYS).reindex(series_index)
        if day["onpromotion"].isna().any():
            raise ValueError(f"Promotions manquantes pour la date {date.date()}.")
        promotions = pd.to_numeric(day["onpromotion"], errors="raise").to_numpy()
        if model_name == "seasonal_naive":
            prediction = matrix[-7].astype(float)
        else:
            features = _feature_row(
                date,
                series,
                promotions,
                matrix,
                stores,
                holiday_rows,
                category_levels,
            )
            log_prediction = np.asarray(model.predict(features), dtype=float)
            if not np.isfinite(log_prediction).all():
                raise ValueError("Le modèle produit une prédiction non finie.")
            prediction = np.expm1(np.clip(log_prediction, 0, log_cap))
        if not np.isfinite(prediction).all() or (prediction < 0).any():
            raise ValueError("Prédictions de ventes invalides.")
        daily = series.copy()
        daily["date"] = date
        daily["sales"] = prediction
        outputs.append(daily)
        matrix = np.vstack([matrix, prediction.astype(np.float32)])

    predictions = pd.concat(outputs, ignore_index=True)
    result = future.drop(columns=["sales"], errors="ignore").merge(
        predictions, on=KEYS, how="left", validate="one_to_one", sort=False
    )
    if result["sales"].isna().any():
        raise ValueError("Certaines lignes futures n'ont pas reçu de prévision.")
    columns = ["id", "date", "store_nbr", "family", "sales"]
    if "id" not in result:
        columns.remove("id")
    return result[columns]


def run_backtest(
    data_dir: Path = DATA_DIR,
    cutoffs: list[str] | None = None,
    horizon: int = HORIZON,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    tables = load_training_tables(data_dir)
    train, stores, holidays = tables["train"], tables["stores"], tables["holidays"]
    cutoff_values = [pd.Timestamp(x) for x in (cutoffs or DEFAULT_CUTOFFS)]
    metric_rows: list[dict[str, Any]] = []
    prediction_rows: list[pd.DataFrame] = []

    for cutoff in cutoff_values:
        future_end = cutoff + pd.Timedelta(days=horizon)
        future = train.loc[train["date"].between(cutoff + pd.Timedelta(days=1), future_end)]
        if future["date"].nunique() != horizon:
            raise ValueError(f"Fenêtre de validation incomplète après {cutoff.date()}.")
        past = train.loc[train["date"].le(cutoff)]
        history = past.loc[past.date > cutoff - pd.Timedelta(days=28)]
        window = past.loc[past.date > cutoff - pd.Timedelta(days=TRAIN_WINDOW_DAYS + 28)]
        feature_rows, category_levels = build_training_features(window, stores, holidays)
        inputs = future.drop(columns="sales")
        baseline = forecast_recursive(
            history, inputs, stores, holidays, model_name="seasonal_naive"
        )
        baseline_score = _rmsle(future["sales"].to_numpy(), baseline["sales"].to_numpy())
        metric_rows.append(
            {
                "cutoff": cutoff.date().isoformat(),
                "model": "seasonal_naive",
                "family": "référence saisonnière",
                "rmsle": baseline_score,
                "fit_seconds": 0.0,
                "n_train": int(len(history)),
                "horizon_days": horizon,
            }
        )
        baseline_predictions = baseline.assign(
            cutoff=cutoff.date().isoformat(),
            model="seasonal_naive",
            actual=future["sales"].to_numpy(),
        )
        prediction_rows.append(baseline_predictions)

        for name in MODEL_NAMES:
            model, fit_seconds, n_train, log_cap = _fit_candidate(
                name, feature_rows, cutoff
            )
            predicted = forecast_recursive(
                history,
                inputs,
                stores,
                holidays,
                model_name=name,
                model=model,
                category_levels=category_levels,
                log_cap=log_cap,
            )
            score = _rmsle(future["sales"].to_numpy(), predicted["sales"].to_numpy())
            metric_rows.append(
                {
                    "cutoff": cutoff.date().isoformat(),
                    "model": name,
                    "family": "régression linéaire régularisée"
                    if name == "ridge"
                    else "gradient boosting",
                    "rmsle": score,
                    "fit_seconds": fit_seconds,
                    "n_train": n_train,
                    "horizon_days": horizon,
                }
            )
            prediction_rows.append(
                predicted.assign(
                    cutoff=cutoff.date().isoformat(),
                    model=name,
                    actual=future["sales"].to_numpy(),
                )
            )
    metrics = pd.DataFrame(metric_rows)
    predictions = pd.concat(prediction_rows, ignore_index=True)
    return metrics, predictions


def select_model(metrics: pd.DataFrame) -> str:
    metrics = metrics.loc[metrics.cutoff != DEFAULT_CUTOFFS[-1]]
    pivot = metrics.pivot(index="cutoff", columns="model", values="rmsle")
    if "seasonal_naive" not in pivot:
        raise ValueError("Le score de la baseline manque.")
    baseline = pivot["seasonal_naive"]
    candidates = []
    for name in MODEL_NAMES:
        if name not in pivot:
            continue
        scores = pivot[name]
        if scores.mean() < baseline.mean() and (scores <= baseline * 1.05).all():
            candidates.append((float(scores.mean()), MODEL_NAMES.index(name), name))
    return min(candidates)[2] if candidates else "seasonal_naive"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def train_release(
    data_dir: Path = DATA_DIR,
    output_dir: Path = MODEL_DIR,
    overwrite: bool = False,
) -> dict[str, Any]:
    metrics, predictions = run_backtest(data_dir)
    selected = select_model(metrics)
    tables = load_training_tables(data_dir)
    train, stores, holidays = tables["train"], tables["stores"], tables["holidays"]
    feature_rows, category_levels = build_training_features(
        train.loc[train.date > train.date.max() - pd.Timedelta(days=TRAIN_WINDOW_DAYS + 28)],
        stores, holidays
    )
    model = None
    train_seconds = 0.0
    n_train = 0
    log_cap = None
    if selected != "seasonal_naive":
        model, train_seconds, n_train, log_cap = _fit_candidate(
            selected, feature_rows, train["date"].max()
        )
    output_dir = Path(output_dir)
    if output_dir.exists() and any(output_dir.iterdir()) and not overwrite:
        raise FileExistsError(
            f"Le dossier modèle contient déjà des fichiers : {output_dir}. "
            "Utilise --overwrite après avoir conservé ce que tu veux garder."
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    bundle = {
        "schema": 1,
        "model_name": selected,
        "model": model,
        "category_levels": category_levels,
        "feature_columns": FEATURES,
        "log_cap": log_cap,
        "train_end": train["date"].max().date().isoformat(),
        "horizon_days": HORIZON,
        "train_window_days": TRAIN_WINDOW_DAYS,
    }
    model_path = output_dir / "model.joblib"
    joblib.dump(bundle, model_path)
    summary = {
        "schema": 1,
        "competition": "store-sales-time-series-forecasting",
        "target": "sales",
        "metric": "RMSLE",
        "direction": "lower_is_better",
        "selected_model": selected,
        "validation_cutoffs": DEFAULT_CUTOFFS[:-1],
        "test_cutoff": DEFAULT_CUTOFFS[-1],
        "horizon_days": HORIZON,
        "train_window_days": TRAIN_WINDOW_DAYS,
        "selected_fit_seconds": train_seconds,
        "selected_training_rows": n_train,
        "metrics": metrics.to_dict(orient="records"),
        "data_sha256": {
            name: _sha256(Path(data_dir) / f"{name}.csv")
            for name in ("train", "stores", "holidays_events")
        },
        "model_sha256": _sha256(model_path),
        "public_kaggle_score": None,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(REPORT_DIR / "model_comparison.csv", index=False)
    predictions.to_csv(REPORT_DIR / "backtest_predictions.csv", index=False)
    return summary


def load_release(model_dir: Path = MODEL_DIR) -> dict[str, Any]:
    model_dir = Path(model_dir)
    manifest_path = model_dir / "manifest.json"
    model_path = model_dir / "model.joblib"
    if not manifest_path.is_file() or not model_path.is_file():
        raise FileNotFoundError(
            f"Modèle absent dans {model_dir}. Exécute `python -m retailforecast.pipeline train`."
        )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if _sha256(model_path) != manifest.get("model_sha256"):
        raise ValueError("Le modèle ne correspond pas à son manifeste.")
    bundle = joblib.load(model_path)
    if bundle.get("schema") != manifest.get("schema"):
        raise ValueError("Version de modèle/manifeste incompatible.")
    return bundle


def make_submission(
    output: Path,
    data_dir: Path = DATA_DIR,
    model_dir: Path = MODEL_DIR,
    overwrite: bool = False,
) -> Path:
    bundle = load_release(model_dir)
    tables = load_training_tables(data_dir)
    future, sample = load_forecast_inputs(data_dir)
    train = tables["train"]
    if (
        len(future) != 1782 * HORIZON
        or future.date.nunique() != HORIZON
        or str(train.date.max().date()) != bundle["train_end"]
    ):
        raise ValueError("Horizon ou historique incompatible avec le modèle.")
    result = forecast_recursive(
        train.loc[train.date > train.date.max() - pd.Timedelta(days=28)],
        future,
        tables["stores"],
        tables["holidays"],
        model_name=bundle["model_name"],
        model=bundle["model"],
        category_levels=bundle["category_levels"],
        log_cap=bundle["log_cap"],
    )
    submission = result[["id", "sales"]]
    if list(submission.columns) != ["id", "sales"] or not submission["id"].equals(
        sample["id"]
    ):
        raise ValueError("La soumission ne respecte pas le format ou l'ordre attendu.")
    if len(submission) != len(sample) or submission.isna().any().any():
        raise ValueError("La soumission a une taille incorrecte ou des valeurs manquantes.")
    if not np.isfinite(submission["sales"]).all() or (submission["sales"] < 0).any():
        raise ValueError("Les prédictions doivent être finies et non négatives.")
    output = Path(output)
    if output.exists() and not overwrite:
        raise FileExistsError(f"Le fichier existe déjà : {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    submission.to_csv(output, index=False)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline local Store Sales.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    train_parser = subparsers.add_parser("train", help="Backtest et entraîne le modèle.")
    train_parser.add_argument("--overwrite", action="store_true")
    subparsers.add_parser("backtest", help="Évalue baseline et modèles sur 16 jours.")
    submission_parser = subparsers.add_parser(
        "submission", help="Crée un CSV local, sans l'envoyer à Kaggle."
    )
    submission_parser.add_argument("--output", type=Path, required=True)
    submission_parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.command == "train":
        result = train_release(overwrite=args.overwrite)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "backtest":
        metrics, _ = run_backtest()
        print(metrics.to_string(index=False))
    else:
        print(make_submission(args.output, overwrite=args.overwrite))


if __name__ == "__main__":
    main()
