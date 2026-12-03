"""Checks the statistics against numbers worked out by hand.

Run with:  pytest -q
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.disproportionality import (  # noqa: E402
    disproportionality, first_signal_quarter, information_component, score_table, two_by_two)


def test_textbook_table():
    # a=20 drug+event, b=980 drug+other, c=200 other+event, d=98800 other+other
    r = disproportionality(20, 980, 200, 98800)
    # PRR = (20/1000) / (200/99000) = 9.9
    assert r["PRR"] == pytest.approx(9.9)
    # ROR = (20*98800) / (980*200) = 10.0816...
    assert r["ROR"] == pytest.approx(20 * 98800 / (980 * 200))
    se = math.sqrt(1 / 20 + 1 / 980 + 1 / 200 + 1 / 98800)
    assert r["ROR_lo"] == pytest.approx(r["ROR"] * math.exp(-1.959964 * se), rel=1e-5)
    assert r["chi2_yates"] > 4


def test_no_association_gives_ratio_one():
    # Event is 1% of reports for the drug and 1% for everything else.
    r = disproportionality(10, 990, 1000, 99000)
    assert r["PRR"] == pytest.approx(1.0)
    assert r["ROR"] == pytest.approx(1.0)
    assert r["ROR_lo"] < 1 < r["ROR_hi"]


def test_zero_cell_uses_haldane():
    r = disproportionality(0, 100, 50, 10000)
    assert np.isfinite(r["ROR"]) and bool(r["haldane_applied"])


def test_two_by_two_from_totals():
    a, b, c, d = two_by_two(20, 1000, 220, 100000)
    assert (a, b, c, d) == (20, 980, 200, 98800)


def test_negative_cell_raises():
    with pytest.raises(ValueError):
        two_by_two(50, 40, 100, 1000)


def test_signal_flags_need_three_cases():
    df = pd.DataFrame(dict(a=[2, 20], n_drug=[1000, 1000], n_event=[10, 220], N=[100000, 100000]))
    out = score_table(df)
    assert not out.loc[0, "signal_evans"]  # strong ratio but only 2 reports
    assert out.loc[1, "signal_evans"] and out.loc[1, "signal_ror"]


def test_ic_shrinks_small_counts():
    # Same observed/expected ratio (10x), very different evidence.
    small = information_component(2, 1000, 20, 100000)       # expected 0.2
    large = information_component(3000, 100000, 3000, 1000000)  # expected 300
    assert small["IC"] < large["IC"]          # shrinkage pulls the small one down
    assert small["IC025"] < 0 < large["IC025"]  # only the large one is a signal


def test_ic_is_zero_when_observed_equals_expected():
    r = information_component(100, 1000, 10000, 100000)  # expected = 100
    assert r["IC"] == pytest.approx(0.0)


def test_first_signal_quarter_is_cumulative():
    ts = pd.DataFrame(dict(quarter=["2020Q1", "2020Q2", "2020Q3"],
                           a=[1, 1, 20], n_drug=[100, 100, 100],
                           n_event=[50, 50, 60], N=[100000] * 3))
    out = first_signal_quarter(ts)
    assert list(out["a"]) == [1, 2, 22]
    assert list(out["signal"]) == [False, False, True]
