import numpy as np
import pandas as pd

from retailforecast.pipeline import (
    FEATURES,
    _estimator,
    build_training_features,
    forecast_recursive,
)


def make_data(days=60):
    dates = pd.date_range("2017-01-01", periods=days, freq="D")
    rows = []
    row_id = 0
    for store in (1, 2):
        for family in ("FOOD", "DRINKS"):
            for offset, date in enumerate(dates):
                if date == pd.Timestamp("2017-01-30"):
                    continue
                rows.append(
                    {
                        "id": row_id,
                        "date": date,
                        "store_nbr": store,
                        "family": family,
                        "sales": float((offset + store) * (1 if family == "FOOD" else 2)),
                        "onpromotion": int(offset % 3 == 0),
                    }
                )
                row_id += 1
    train = pd.DataFrame(rows)
    stores = pd.DataFrame(
        {
            "store_nbr": [1, 2],
            "city": ["A", "B"],
            "state": ["S", "S"],
            "type": ["D", "E"],
            "cluster": [1, 2],
        }
    )
    holidays = pd.DataFrame(
        columns=["date", "type", "locale", "locale_name", "transferred"]
    )
    return train, stores, holidays


def test_training_features_use_only_past_sales():
    train, stores, holidays = make_data()
    cutoff = pd.Timestamp("2017-02-20")
    original, _ = build_training_features(train, stores, holidays)
    changed = train.copy()
    changed.loc[changed["date"] > cutoff, "sales"] *= 100
    modified, _ = build_training_features(changed, stores, holidays)

    left = original.loc[original["date"] <= cutoff, ["date", *FEATURES]]
    right = modified.loc[modified["date"] <= cutoff, ["date", *FEATURES]]
    pd.testing.assert_frame_equal(left.reset_index(drop=True), right.reset_index(drop=True))


def test_holiday_gap_is_represented_as_zero_sales():
    train, stores, holidays = make_data()
    features, _ = build_training_features(train, stores, holidays)

    row = features.loc[
        (features["date"] == pd.Timestamp("2017-01-31"))
        & (features["store_nbr"] == 1)
        & (features["family"] == "FOOD")
    ].iloc[0]
    assert row["lag_1"] == 0


def test_recursive_weekly_naive_uses_no_future_actual_sales():
    train, stores, holidays = make_data()
    history = train.loc[train["date"] <= "2017-02-15"].copy()
    dates = pd.date_range("2017-02-16", periods=16, freq="D")
    future = pd.MultiIndex.from_product(
        [dates, [1, 2], ["FOOD", "DRINKS"]], names=["date", "store_nbr", "family"]
    ).to_frame(index=False)
    future["onpromotion"] = 0
    future["id"] = np.arange(len(future))

    first = forecast_recursive(
        history, future, stores, holidays, model_name="seasonal_naive"
    )
    future["sales"] = 1_000_000
    second = forecast_recursive(
        history, future, stores, holidays, model_name="seasonal_naive"
    )
    pd.testing.assert_series_equal(first["sales"], second["sales"])


def test_hist_gradient_boosting_accepts_categorical_features():
    train, stores, holidays = make_data()
    features, _ = build_training_features(train, stores, holidays)
    model = _estimator("hist_gradient_boosting")
    model.fit(features[FEATURES], np.log1p(features["sales"].to_numpy()))
    assert np.isfinite(model.predict(features[FEATURES].head(8))).all()
