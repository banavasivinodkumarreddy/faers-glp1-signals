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



def test_deduplicate_ties_are_deterministic():
    """Same receive date and case number: the higher report id is kept,
    whatever the input order (an unstable sort used to pick either)."""
    base = dict(drug="X", event="E", sex="2", country="US", age_years=50,
                all_reactions="E", all_substances="X", receivedate="20240101",
                companynumb="C1")
    rows = [dict(base, safetyreportid=i) for i in (5, 9, 7)]
    for order in (rows, rows[::-1], [rows[1], rows[0], rows[2]]):
        assert list(deduplicate(pd.DataFrame(order)).safetyreportid) == [9]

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


# ---- confirmatory methods (paper/protocol.md) ---------------------------------
from src.confirmatory import binary_segmentation, poisson_glm, segmented_its  # noqa: E402


def test_poisson_glm_recovers_known_rate():
    rng = np.random.default_rng(1)
    n = np.full(400, 1000.0)
    x = rng.normal(size=400)
    y = rng.poisson(n * np.exp(-4 + 0.5 * x))
    X = np.column_stack([np.ones_like(x), x])
    beta, se, disp, _ = poisson_glm(y, X, np.log(n))
    assert abs(beta[0] + 4) < 0.05 and abs(beta[1] - 0.5) < 0.05
    assert disp == pytest.approx(1.0, abs=0.25)


def test_segmented_its_finds_level_jump_not_slope():
    n = np.full(24, 5000.0)
    rate = np.where(np.arange(24) >= 12, 0.004, 0.001)
    a = n * rate
    res = segmented_its(a, n, 12)
    assert res["level_change_RR"] == pytest.approx(4.0, rel=1e-3)
    assert res["slope_change_RR"] == pytest.approx(1.0, rel=1e-3)


def test_binary_segmentation_two_steps():
    n = np.full(30, 1000.0)
    a = np.concatenate([np.full(10, 5.0), np.full(10, 20.0), np.full(10, 80.0)])
    found = binary_segmentation(a, n)
    assert [f["index"] for f in found] == [10, 20]


def test_binary_segmentation_ignores_flat_series():
    n = np.full(30, 1000.0)
    assert binary_segmentation(np.full(30, 10.0), n) == []


def test_events_clause_matches_any_term():
    from src.openfda import events_clause
    c = events_clause(["ILEUS", "ILEUS PARALYTIC"])
    assert c == 'patient.reaction.reactionmeddrapt.exact:("ILEUS"+"ILEUS+PARALYTIC")'


def test_ebgm_shrinks_small_counts_not_large_ones():
    from src.ebgm import fit_prior, posterior
    rng = np.random.default_rng(1)
    E = rng.uniform(0.5, 50, 400)
    lam = np.where(rng.random(400) < 0.8, rng.gamma(4, 0.25, 400), rng.gamma(2, 3, 400))
    n = rng.poisson(lam * E)
    prior = fit_prior(n, E)
    assert prior["converged"]
    post = posterior(np.array([2, 2000]), np.array([0.1, 100.0]), prior)
    # 2 reports vs 0.1 expected (ratio 20) is pulled far down; 2000 vs 100 stays near 20
    assert post["EBGM"][0] < 10
    assert abs(post["EBGM"][1] - 20) < 0.5
    assert np.all(post["EB05"] < post["EBGM"]) and np.all(post["EBGM"] < post["EB95"])


def test_deduplicate_cases_keeps_latest_version_and_drops_deleted():
    from src.faers_ascii import deduplicate_cases
    r = pd.DataFrame(dict(caseid=["1", "1", "2", "3"], caseversion=["1", "2", "1", "1"],
                          primaryid=["11", "12", "21", "31"],
                          fda_dt=["20200101", "20210101", "20200101", "20200101"]))
    out = deduplicate_cases(r, deleted={"3"})
    assert sorted(out.primaryid) == ["12", "21"]


def test_bh_qvalues_match_hand_calculation():
    from src.disproportionality import bh_qvalues
    # p sorted: 0.01, 0.02, 0.03, 0.5 -> raw 0.04, 0.04, 0.04, 0.5
    assert np.allclose(bh_qvalues([0.5, 0.01, 0.03, 0.02]), [0.5, 0.04, 0.04, 0.04])


def test_faers_ascii_reduce_quarter_handles_reissued_files(tmp_path):
    """2018 Q1 was reissued as DEMO18Q1_new.txt etc.; the reader must pick
    the _new tables and flag drugs, suspect roles and events correctly."""
    import zipfile
    from src.faers_ascii import reduce_quarter
    zp = tmp_path / "q.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("ascii/DEMO18Q1.txt", "primaryid$caseid$caseversion$fda_dt\n9$9$1$20180101\n")
        z.writestr("ascii/DEMO18Q1_new.txt",
                   "primaryid$caseid$caseversion$fda_dt$init_fda_dt$event_dt\n"
                   "11$1$1$20180105$20180105$201712\n12$2$1$20180106$20180106$\n")
        z.writestr("ascii/DRUG18Q1_new.txt", "primaryid$role_cod$drugname$prod_ai\n"
                   "11$PS$OZEMPIC$SEMAGLUTIDE\n12$C$OZEMPIC$SEMAGLUTIDE\n")
        z.writestr("ascii/REAC18Q1_new.txt", "primaryid$pt\n11$Impaired gastric emptying\n12$Nausea\n")
        z.writestr("deleted/DELETE18Q1.txt", "77\n")
    t, deleted = reduce_quarter(zp, ["SEMAGLUTIDE"], ["IMPAIRED GASTRIC EMPTYING", "NAUSEA"])
    t = t.set_index("primaryid")
    assert list(t.index) == ["11", "12"]                      # _new table used
    assert t.loc["11", "sus_SEMAGLUTIDE"] and not t.loc["12", "sus_SEMAGLUTIDE"]
    assert t.loc["12", "any_SEMAGLUTIDE"]                     # concomitant still "any"
    assert t.loc["11", "evt_IMPAIRED GASTRIC EMPTYING"] and t.loc["12", "evt_NAUSEA"]
    assert deleted == {"77"}
