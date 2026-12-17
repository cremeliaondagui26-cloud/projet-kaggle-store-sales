"""Tests d'intégration après entraînement et création du CSV."""
from io import BytesIO

import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from retailforecast.pipeline import (
    PROJECT_ROOT, REPORT_DIR, load_forecast_inputs, load_release, select_model,
    forecast_recursive, DATA_DIR,
)


def test_submission():
    future, sample = load_forecast_inputs()
    result = pd.read_csv(PROJECT_ROOT / "submissions/submission.csv")
    assert result.columns.tolist() == ["id", "sales"]
    assert sample.id.equals(result.id) and len(result) == 28512
    assert future.date.nunique() == 16 and future.id.is_unique
    assert np.isfinite(result.sales).all() and result.sales.min() >= 0
    assert result.sales.max() > 0


def test_holdout_and_model():
    metrics = pd.read_csv(REPORT_DIR / "model_comparison.csv")
    metrics.loc[metrics.cutoff == "2017-07-30", "rmsle"] = np.inf
    assert select_model(metrics) == load_release()["model_name"]


def test_overlap_rejected():
    history = pd.read_csv(DATA_DIR / "train.csv", nrows=1782 * 28)
    with pytest.raises(ValueError, match="lendemain"):
        forecast_recursive(history, history.tail(1782), None, None, "seasonal_naive")


def test_pages_and_export(monkeypatch):
    exports = []
    original = st.download_button

    def capture(*args, **kwargs):
        exports.append(pd.read_csv(BytesIO(kwargs["data"])))
        return original(*args, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    app = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=180).run()
    assert len(app.metric) >= 7 and not app.exception
    for page in app.radio[0].options[1:]:
        app.radio[0].set_value(page).run()
        assert not app.exception and not app.error, page
        if page == "Exploration des ventes":
            app.selectbox[0].set_value(44)
            app.selectbox[1].set_value("GROCERY I")
            app.date_input[0].set_value((pd.Timestamp("2017-08-01").date(), pd.Timestamp("2017-08-10").date())).run()
            assert len(app.get("plotly_chart")) == 2 and len(app.metric) == 3
        if page == "Prévisions":
            app.selectbox[0].set_value(44)
            app.selectbox[1].set_value("GROCERY I")
            app.button[0].click().run()
            assert not app.exception and not app.error
            assert app.get("plotly_chart") and app.get("download_button")
            out = exports[-1]
            assert len(out) == 16 and out.store_nbr.eq(44).all() and out.family.eq("GROCERY I").all()
            batch = pd.read_csv(PROJECT_ROOT / "submissions/submission.csv").set_index("id")
            np.testing.assert_allclose(out.sales, batch.loc[out.id, "sales"], rtol=1e-5)
        if page == "Comparaison des modèles":
            assert len(app.get("plotly_chart")) >= 2


def test_model_ignores_future_targets():
    train = pd.read_csv(DATA_DIR / "train.csv", nrows=1782 * 44)
    one = train[(train.store_nbr == 44) & (train.family == "GROCERY I")]
    stores = pd.read_csv(DATA_DIR / "stores.csv")
    holidays = pd.read_csv(DATA_DIR / "holidays_events.csv")
    bundle = load_release()

    def predict(future):
        return forecast_recursive(
            one.head(28), future, stores, holidays, bundle["model_name"],
            bundle["model"], bundle["category_levels"], bundle["log_cap"]
        )

    future = one.tail(16)
    pd.testing.assert_frame_equal(predict(future), predict(future.drop(columns="sales")))
    with pytest.raises(ValueError, match="lendemain"):
        predict(future.iloc[1:])
    with pytest.raises(ValueError, match="promotion"):
        predict(future.assign(onpromotion=-1))


def test_calendar_transfers_and_unpredictable_events():
    from retailforecast.pipeline import _holiday_store_rows
    events = pd.read_csv(DATA_DIR / "holidays_events.csv", parse_dates=["date"])
    stores = pd.read_csv(DATA_DIR / "stores.csv")
    for mask in (events.transferred, events.type.eq("Event")):
        assert _holiday_store_rows(events[mask], stores).empty
    active = _holiday_store_rows(events[events.type.eq("Transfer")], stores)
    assert not active.empty
    assert not active.duplicated(["date", "store_nbr"]).any()
