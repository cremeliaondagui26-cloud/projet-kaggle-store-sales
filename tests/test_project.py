from io import BytesIO
from datetime import date
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src.data import ROOT, load, validate, SUB, REPORT
from src.service import series, generate, export, load_model
from src.forecast import features, holidays, BASE, predict, ORIGINS, rmsle
from src.train import choose


@pytest.fixture(scope="module")
def pair():
    history, plan = load()
    return series(history, 44, "BEVERAGES"), series(plan, 44, "BEVERAGES")


def test_calendar(pair):
    h, p = pair
    assert len(h) == 1684 and len(p) == 16
    assert h.date.max() < p.date.min()
    assert all((ORIGINS[1:] - ORIGINS[:-1]).days == 16)
    assert ORIGINS[-1] == p.date.min()


def test_no_future_sales(pair):
    h, _ = pair
    future = h.tail(16)
    past = h.iloc[:-16]
    x = features(past, future, holidays())
    changed = h.copy()
    changed.loc[changed.date >= future.date.min(), "sales"] = 999999
    pd.testing.assert_frame_equal(x, features(changed, changed.tail(16), holidays()))
    assert np.isfinite(x).all().all()
    np.testing.assert_allclose(
        predict((BASE, None), x), np.resize(past.sales.tail(7), 16)
    )


def test_model_csv(pair):
    h, p = pair
    model = load_model()
    q = generate(model, h, p)
    assert q.sales.ge(0).all() and len(q) == 16
    result = pd.read_csv(BytesIO(export(q)))
    sub = pd.read_csv(SUB)
    np.testing.assert_allclose(result.sales, sub.set_index("id").loc[p.id, "sales"])
    assert rmsle(result.sales, q.sales) < 1e-10
    assert not generate(model, h, p, 0).sales.equals(q.sales)


def test_bad_inputs(pair):
    h, p = pair
    for bad in [p.iloc[:-1], p.assign(onpromotion=-1), p.assign(store_nbr=99)]:
        with pytest.raises(ValueError):
            generate(load_model(), h, bad)
    with pytest.raises(ValueError):
        series(h, 999, "BEVERAGES")
    with pytest.raises(ValueError):
        generate(load_model(), h, p, -1)


def test_submission():
    from src.data import read

    p = read("test")
    s = pd.read_csv(SUB)
    validate(s, p)
    for invalid in [
        s.iloc[::-1],
        s.assign(sales=np.nan),
        s.assign(sales=-1),
        s.drop(columns="sales"),
    ]:
        with pytest.raises(ValueError):
            validate(invalid, p)


def test_selection():
    folds = pd.read_csv(REPORT / "fenetres.csv")
    scores = folds[folds["début"] < "2017-07-31"].pivot(
        index="début", columns="modèle", values="RMSLE"
    )
    assert scores.shape == (3, 7)
    assert choose(scores) == load_model()[0]


def test_app_pages():
    a = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    assert not a.exception and not a.error
    assert len(a.radio[0].options) == 7
    a.button[0].click().run()
    a.selectbox[0].select(3).run()
    a.selectbox[1].select("PRODUCE").run()
    a.button[0].click().run()
    assert len(a.get("download_button")) == 1
    assert a.session_state["result"][:2] == (3, "PRODUCE")
    assert len(a.dataframe[0].value) == 16
    a.selectbox[0].select(44).run()
    assert not a.get("download_button")
    for i, name in enumerate(a.radio[0].options):
        a.radio[0].set_value(name).run()
        assert not a.exception and not a.error
        if i in (0, 1, 3, 4):
            assert a.get("plotly_chart")
        if i == 1:
            a.date_input[0].set_value((date(2017, 7, 1), date(2017, 7, 7))).run()
            assert a.metric[-1].value == "7"
