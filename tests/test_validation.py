"""Tests for the signal-validation tools.  Run with:  pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.validation import (  # noqa: E402
    change_point, deduplicate, intraclass_ror, time_to_onset_days, weibull_tto)


def test_change_point_finds_the_jump():
    n = np.full(12, 1000)
    a = np.array([5, 4, 6, 5, 5, 4, 50, 55, 48, 52, 51, 49])  # jumps at index 6
    cp = change_point(a, n)
    assert cp["index"] == 6
    assert cp["fold"] == pytest.approx(305 / 29, rel=1e-6)


def test_change_point_none_for_flat_series():
    cp = change_point(np.full(10, 5), np.full(10, 1000))
    assert cp["index"] is None


def test_weibull_shape_recovers_truth():
    rng = np.random.default_rng(1)
    early = 100 * rng.weibull(0.6, 400)   # shape 0.6 = early hazard
    late = 100 * rng.weibull(2.5, 400)    # shape 2.5 = late hazard
    e, l = weibull_tto(early, n_boot=200), weibull_tto(late, n_boot=200)
    assert e["shape"] == pytest.approx(0.6, abs=0.12) and e["pattern"].startswith("early")
    assert l["shape"] == pytest.approx(2.5, abs=0.4) and l["pattern"].startswith("late")


def test_weibull_needs_ten_cases():
    assert weibull_tto([1, 2, 3])["pattern"] == "too few cases"


def test_time_to_onset_handles_partial_dates():
    assert time_to_onset_days("20230101", "20230111") == 10
    assert time_to_onset_days("202301", "202302") == 31          # both set to the 15th
    assert time_to_onset_days("2023", "20230301") is None         # year only: too vague
    assert time_to_onset_days("20230301", "20230101") is None     # event before start


def test_deduplicate_by_case_number_and_fingerprint():
    base = dict(drug="X", event="E", sex="2", country="US", age_years=50.2,
                all_reactions="E", all_substances="X")
    df = pd.DataFrame([
        dict(base, safetyreportid=1, receivedate="20240101", companynumb="C1"),
        dict(base, safetyreportid=2, receivedate="20240301", companynumb="C1"),  # same case no.
        dict(base, safetyreportid=3, receivedate="20240201", companynumb=None),  # same fingerprint
        dict(base, safetyreportid=4, receivedate="20240201", companynumb=None, age_years=None),
    ])
    out = deduplicate(df)
    assert set(out.safetyreportid) == {2, 4}  # newest kept; unknown-age case never merged


def test_intraclass_ror_symmetry():
    t = pd.DataFrame(dict(stratum="all", event="E", drug=["A", "B"],
                          a=[20, 10], n_drug=[1000, 1000]))
    r = intraclass_ror(t).set_index("drug")
    assert r.loc["A", "ROR_intraclass"] == pytest.approx(1 / r.loc["B", "ROR_intraclass"])


def test_cross_correlation_finds_lead():
    from src.timeseries import cross_correlation
    rng = np.random.default_rng(3)
    x = np.exp(np.cumsum(rng.normal(0, 0.3, 120))) * 100
    y = np.r_[np.full(2, 100.0), x[:-2]]          # y copies x two steps later
    cc = pd.DataFrame(cross_correlation(x, y, 4))
    assert int(cc.loc[cc.r.idxmax(), "lag"]) == 2


def test_granger_detects_predictive_series():
    from src.timeseries import granger_f
    rng = np.random.default_rng(4)
    x = np.exp(np.cumsum(rng.normal(0, 0.3, 150))) * 100
    y = np.r_[np.full(1, 100.0), x[:-1]] * np.exp(rng.normal(0, 0.05, 150))
    assert granger_f(x, y)["p_value"] < 0.01      # x's past predicts y
    noise = np.exp(np.cumsum(rng.normal(0, 0.3, 150))) * 100
    assert granger_f(noise, y)["p_value"] > 0.01  # unrelated series does not
