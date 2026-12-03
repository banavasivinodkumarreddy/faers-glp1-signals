# Part 3. The statistics, step by step

## 3.1 The question

FAERS has no denominator, so we cannot ask "what fraction of semaglutide users get pancreatitis?". We ask a different question instead:

> Among all reports that mention semaglutide, is pancreatitis mentioned **more often** than it is among reports for every other drug?

If yes, the pair is **disproportionately reported**. That is all a disproportionality "signal" means.

## 3.2 The 2x2 table

For one drug (D) and one event (E), sort every FAERS report in the time window into four boxes:

|  | Event E reported | Any other event |
|---|---|---|
| **Drug D** | a | b |
| **All other drugs** | c | d |

We download four totals from openFDA and back out the boxes:

* `a` = reports with D **and** E
* `n_drug` = reports with D, so `b = n_drug - a`
* `n_event` = reports with E, so `c = n_event - a`
* `N` = all reports, so `d = N - a - b - c`

Code: `two_by_two()` in [`src/disproportionality.py`](../src/disproportionality.py).

## 3.3 A worked example with made-up round numbers

Say there are 100,000 reports. 1,000 mention drug D. 220 mention event E. 20 mention both.

|  | E | not E | total |
|---|---|---|---|
| D | a = 20 | b = 980 | 1,000 |
| not D | c = 200 | d = 98,800 | 99,000 |

**PRR (proportional reporting ratio)**

* Share of D reports that mention E: 20 / 1,000 = 2.0%
* Share of other reports that mention E: 200 / 99,000 = 0.202%
* PRR = 2.0 / 0.202 = **9.9**

So E is about ten times more common in D's reports than elsewhere.

**ROR (reporting odds ratio)**

* Odds of E among D reports: 20 / 980
* Odds of E among others: 200 / 98,800
* ROR = (20 x 98,800) / (980 x 200) = **10.1**

When the event is rare, PRR and ROR are almost the same number. They differ when the event makes up a big share of a drug's reports (nausea for GLP-1 drugs is a good example).

This exact example is a unit test in [`tests/test_disproportionality.py`](../tests/test_disproportionality.py), so you can see the code reproduces the hand calculation.

## 3.4 Confidence intervals

A ratio from 5 reports is much shakier than one from 5,000. The 95% confidence interval shows how shaky. Ratios are skewed, so we work on the log scale where they behave like a normal distribution:

* `SE(ln ROR) = sqrt(1/a + 1/b + 1/c + 1/d)`
* `95% CI = exp( ln ROR +/- 1.96 x SE )`
* `SE(ln PRR) = sqrt(1/a - 1/(a+b) + 1/c - 1/(c+d))`

Notice `1/a` dominates when `a` is small. That is why few reports give wide intervals.

If any box is zero, the ratio breaks (division by zero). We then add 0.5 to every box of that table, the **Haldane-Anscombe correction**.

## 3.5 When do we call something a signal?

Two common rules, both used here:

1. **Evans rule** (Evans et al., 2001, used by the UK regulator): `a >= 3` **and** `PRR >= 2` **and** chi-square (with Yates correction) `>= 4`.
2. **ROR rule**: `a >= 3` **and** the **lower** end of the ROR 95% CI is above 1.

The `a >= 3` part stops a single odd report from becoming a "signal".

Columns `signal_evans` and `signal_ror` in `results/tables/` hold these flags.

## 3.6 What a signal does NOT mean

* It is not a risk or an incidence. An ROR of 10 does **not** mean "10 times more likely to happen to you".
* It is not causal. It can come from any bias in Part 2.
* The size of the ROR is not a ranking of danger. Rare events reported in a burst can have huge RORs.
* We tested many drug and event pairs. A few will pass the rule by chance. We did not correct for multiple testing, which is common in screening but worth saying out loud.

## 3.7 Other methods you should know exist

* **Bayesian methods** shrink unstable ratios from small counts toward 1. The FDA has used the **multi-item gamma Poisson shrinker (MGPS / EBGM)**, and the WHO Uppsala Monitoring Centre uses the **information component (IC)** from a Bayesian neural network approach (BCPNN). They are a natural next step for this repo.
* **Restricting the comparator** (for example only other diabetes drugs such as DPP-4 inhibitors or SGLT2 inhibitors) reduces confounding by indication.

Next: [Part 4. Reading the results](04_results_walkthrough.md)
