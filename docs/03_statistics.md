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

## 3.7 A Bayesian measure: the information component (IC)

RORs from small counts jump around. Three reports can give an ROR of 50. Bayesian methods fix this with **shrinkage**: they pull estimates from small counts toward "no association" until the evidence piles up.

The WHO Uppsala Monitoring Centre (which runs VigiBase, the global database) uses the **information component**:

* Expected count if drug and event were unrelated: `E = (a+b)(a+c) / N`
* `IC = log2( (a + 0.5) / (E + 0.5) )`
* `IC025 = IC - 3.3(a+0.5)^-0.5 - 2(a+0.5)^-1.5`, the lower end of a 95% credibility interval (a closed form approximation published by Norén and colleagues in 2013)
* **Signal if IC025 > 0**

Read IC as "how many doublings more reports than expected". IC = 1 means twice as many, IC = 3 means eight times. The `+0.5` is the shrinkage: with 2 observed and 0.2 expected, the raw ratio is 10, but the IC lower bound stays below 0. The unit test `test_ic_shrinks_small_counts` shows exactly this.

The FDA's equivalent is **EBGM** (empirical Bayes geometric mean, from the multi-item gamma Poisson shrinker). It needs a model fitted across all drug and event pairs in the database, which is beyond what this repo downloads, so IC was used instead.

In this project the IC and ROR rules agreed on every one of the 85 targeted pairs, because the counts are large. Shrinkage matters most for rare events and new drugs.

## 3.8 Changing the comparator

"All other drugs" mixes chemotherapy, antidepressants, vaccines and everything else. Diabetes problems will always look over-reported for diabetes drugs. A **restricted comparator** asks a sharper question:

> Among diabetes drugs, is this event reported more often with a GLP-1 drug than with DPP-4 or SGLT2 inhibitors?

Here `c` and `d` come from reports that mention a DPP-4 inhibitor (sitagliptin, linagliptin, saxagliptin, alogliptin) or an SGLT2 inhibitor (empagliflozin, dapagliflozin, canagliflozin, ertugliflozin) and **no** GLP-1 drug. FAERS stores some of these as salts ("sitagliptin phosphate"), so both spellings are searched.

Caveat: semaglutide and tirzepatide are also used for weight loss in people without diabetes, while DPP-4 and SGLT2 inhibitors are not. So the restricted comparator fits liraglutide, dulaglutide and exenatide best.

## 3.9 Time to signal

All results above use the full 2015 to 2026 window. But a safety team watches data arrive over time. So we rebuild the 2x2 table **cumulatively**, one quarter at a time, and record:

* the **first** quarter the ROR rule was met, and
* the **stable** quarter, after which the signal never switched off again.

This answers questions like "was this pattern visible before it made the news?". Code: `first_signal_quarter()` in `src/disproportionality.py`.

Next: [Part 4. Reading the results](04_results_walkthrough.md)
