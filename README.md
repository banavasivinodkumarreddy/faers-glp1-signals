# GLP-1 drug safety signals in FAERS

[![tests-and-pipeline](https://github.com/banavasivinodkumarreddy/faers-glp1-signals/actions/workflows/ci.yml/badge.svg)](https://github.com/banavasivinodkumarreddy/faers-glp1-signals/actions/workflows/ci.yml)

Which side effects are reported **more often than expected** for five GLP-1 receptor agonists (semaglutide, liraglutide, tirzepatide, dulaglutide, exenatide) in the FDA Adverse Event Reporting System, and how much of that is real pharmacology versus who reported it and when?

This is a reproducible pharmacovigilance project built only on **public data** (openFDA). It computes the standard disproportionality measures (**PRR**, **ROR** with 95% confidence intervals, and the Bayesian **information component** used by the WHO), checks them against known side effects, and stress-tests them three ways: who reported, which comparator, and **when the signal first appeared**.

**What is different from the many published FAERS GLP-1 studies:** it goes past detection to **signal validation**, and asks a research question nobody has quantified: *did public attention create these signals, or only amplify them?* It combines

* **time-resolved disproportionality** (quarter-by-quarter tables plus automatic change-point detection of reporting surges),
* **case-level review** of 7,375 individual reports (deduplication, drug role, indication, confounding co-medication, Weibull time to onset),
* **measured attention** from Wikipedia pageviews and PubMed publication counts (lead-lag and Granger tests),
* a **real exposure denominator** from Medicare Part D claims, and
* a **Bradford Hill evidence scorecard** per signal,
* **pre-specified confirmatory tests** written into a [protocol](paper/protocol.md), committed *before* they were run and registered on [OSF](https://osf.io/6ecg4): negative-control events, interrupted time series at fixed external dates, a deduplicated suspect-only recount, and **replication in a second national database** (Health Canada's Canada Vigilance), and
* **post hoc stress tests** added in December 2026: grouped MedDRA terms, the FDA's EBGM, a weight-loss-drug comparator, full case-level deduplication from the FDA quarterly files, a false discovery rate check and the delay from event to report (see [`CHANGELOG.md`](CHANGELOG.md)).

A draft research letter written to the READUS-PV reporting guideline is in [`paper/manuscript.md`](paper/manuscript.md).

![Evidence scorecard](results/figures/fig13_evidence_scorecard.png)

> **Not medical advice.** A disproportionality signal means an event is reported more often than expected. It is not a risk estimate and does not show that a drug causes anything.

![Forest plot of reporting odds ratios](results/figures/fig1_forest_targeted.png)

## Headline result

| Signal | Before the reporting surge | After | Verdict |
|---|---|---|---|
| Semaglutide + impaired gastric emptying | Stable signal since **2018**, ROR 24 | ROR 93 (surge 2024 Q3) | **Amplified** by attention, not created. Holds against other diabetes drugs and within class; early onset; mechanism expected |
| Semaglutide + NAION (optic nerve stroke) | Weak signal, ROR 3.8 | ROR 93 (surge 2024 Q3) | **Amplified 24-fold**. Still strong among clinicians and specific to semaglutide within the class; the strongest case for formal study |
| Tirzepatide + NAION | No signal (ROR 0.7) | ROR 6.7 | **Emerged with attention**; not specific within class |
| Semaglutide + suicidal ideation | No signal (ROR 0.6) | ROR 2.1 | **Emerged with attention**; a quarter of cases co-report psychiatric or suicidality-warning drugs |

**Confirmatory tests (pre-specified):**

| Test | Result |
|---|---|
| 8 negative-control events (ligament sprain, herpes zoster, road accidents...) | 0 of 16 drug-event combinations flagged or surged, so the method is not finding surges everywhere |
| Reporting jump at the fixed external date | Yes for semaglutide + gastric emptying (2023 Q3 lawsuits, rate ratio 5.8) and + NAION (2024 Q3 first study, 13.5). No for suicidal ideation: its rise started in 2022 Q4, before the EMA review |
| Deduplicated, suspect-only recount | Every headline signal holds (semaglutide + NAION ROR 93 to 85) |
| Replication in Canada Vigilance (1.2 million reports) | Semaglutide + gastric emptying (ROR 73), + NAION (136, 20 cases) and + suicidal ideation (3.4) replicate. Tirzepatide + NAION has no Canadian case |

![Negative controls and replication](results/figures/fig14_negative_controls_replication.png)
![Interrupted time series](results/figures/fig15_interrupted_time_series.png)

**Grouped-term check (added Dec 14 2026).** One clinical idea can be split across several MedDRA terms, so each headline event was re-tested as a group (a report counts once if it has any term in the group). Table: [`term_group_sensitivity.csv`](results/tables/term_group_sensitivity.csv).

| Group (terms) | Semaglutide ROR, single term | Grouped |
|---|---|---|
| Gastric emptying + GI hypomotility + ileus + paralytic ileus | 93 | 42 (40 to 43) |
| Ischaemic optic neuropathy + optic nerve infarction | 93 | 90 (83 to 98) |
| Plus optic neuropathy (broad) | 93 | 48 (45 to 52) |
| Suicidal ideation + behaviour + attempt + completed suicide + self-injury | 2.1 | **0.92 (0.87 to 0.99)** |

The gastric emptying and NAION signals stay very strong when grouped. The suicidal ideation signal **disappears** once the more serious suicidality terms are included (also in health-professional reports, 1.07, 0.98 to 1.17). That fits a signal driven by reporting of thoughts, not acts, and agrees with the FDA's January 2026 decision to remove the suicidality warning.

**EBGM check (added Dec 15 2026).** EBGM is the Bayesian measure the FDA itself uses (MGPS, DuMouchel 1999). It shrinks small counts towards the average, and its usual signal rule (lower 5% limit EB05 of at least 2) is stricter than "ROR lower limit above 1". Table: [`ebgm_targeted.csv`](results/tables/ebgm_targeted.csv).

| Pair | EBGM (EB05 to EB95) | Signal by EBGM? |
|---|---|---|
| Semaglutide + impaired gastric emptying | 57 (56 to 59) | Yes |
| Semaglutide + NAION | 58 (55 to 61) | Yes |
| Tirzepatide + NAION | 6.3 (5.5 to 7.2) | Yes |
| Semaglutide + suicidal ideation | 2.1 (1.98 to 2.2) | **No**, just under the line |

Of 67 targeted pairs flagged by ROR, 53 are also flagged by EBGM; the other 14 are weak (ROR around 1.5 to 2.2). EBGM values are smaller than ROR because EBGM compares with all reports while ROR compares with reports *without* the drug; the ranking is the same.

**Weight-loss drug comparator (added Dec 16 2026).** Many people take semaglutide and tirzepatide for weight loss, not diabetes, so they were also compared with reports for drugs used only for weight loss (phentermine, orlistat, lorcaserin, setmelanotide; 14,344 reports with no GLP-1 drug). Table: [`comparator_obesity.csv`](results/tables/comparator_obesity.csv).

| Pair | ROR vs diabetes drugs | ROR vs weight-loss drugs (95% CI) |
|---|---|---|
| Semaglutide + impaired gastric emptying | 76 | 72 (36 to 143) |
| Semaglutide + NAION | 105 | no NAION reports for weight-loss drugs, lower limit 16 |
| Tirzepatide + NAION | 11 | no comparator reports, lower limit 1.7 (very uncertain) |
| Semaglutide + suicidal ideation | 4.5 | **1.18 (0.95 to 1.46), no signal** |

Gastric emptying and NAION stay strong against people treated for the same condition. Suicidal ideation does not: against other weight-loss drugs it is reported about as often, which points to the population (people treated for obesity) rather than the drug. This is the third check, with grouped terms and EBGM, in which that signal fades.

**Full case-level deduplication (added Dec 18 2026).** openFDA keeps one record per report but does not merge follow-up reports about the same case. The FDA's quarterly FAERS files (2015 Q1 to 2026 Q2, 46 quarters, 18.6 million report versions) were downloaded and deduplicated the way the FDA recommends: latest version of each case, deleted cases removed, giving 15.8 million cases. Each targeted pair was then recounted with the drug in a **suspect** role only. Table: [`dedup_all_pairs.csv`](results/tables/dedup_all_pairs.csv).

84 of 85 pairs reach the same conclusion. The headline signals get slightly stronger: semaglutide + gastric emptying ROR 93 to 113, + NAION 93 to 113, + suicidal ideation 2.1 to 2.4. The one change is semaglutide + alopecia, which becomes a borderline signal (ROR 1.08, lower limit 1.02). Code: [`fetch_faers_quarterly.py`](workflow/scripts/fetch_faers_quarterly.py), [`score_dedup_all.py`](workflow/scripts/score_dedup_all.py).

**Newest quarter, 2026 Q3 (added Dec 21 2026).** The FDA's July to September 2026 file was added to the deduplicated case data ([`update_quarter.py`](workflow/scripts/update_quarter.py), table [`update_latest_quarter.csv`](results/tables/update_latest_quarter.csv)). Suspect-only, deduplicated ROR, data to June 2026 versus data to September 2026:

| Pair | To June 2026 | To September 2026 |
|---|---|---|
| Semaglutide + gastric emptying | 103 (3,373 cases) | 116 (4,487 cases) |
| Semaglutide + NAION | 112 (839) | 128 (1,129) |
| Semaglutide + suicidal ideation | 2.4 (700) | 2.3 (755) |
| Tirzepatide + gastric emptying | 18.6 (1,536) | 17.2 (1,805) |
| Tirzepatide + NAION | 6.8 (145) | 6.8 (185) |

Every conclusion is unchanged. Gastric emptying and NAION reports for semaglutide are still rising fast (about a third more cases in one quarter), consistent with continuing litigation and media coverage in the months before the FDA's November 2026 NAION warning. Note: when a case is updated in the new quarter its latest version moves there, so the "to June" counts here are slightly lower than in the main deduplication table.

**When events happened versus when they were reported (added Dec 22 2026).** Using the FDA quarterly files, each deduplicated case with a month-level event date (6.5 million cases, suspect role) was placed in a quarter twice: by when the event happened and by when the case was first reported. Tables: [`time_to_signal_event_date.csv`](results/tables/time_to_signal_event_date.csv), [`report_lag_headline.csv`](results/tables/report_lag_headline.csv).

| Pair | Signal by event date | Signal by report date | Median delay from event to report | Reported more than a year late |
|---|---|---|---|---|
| Semaglutide + gastric emptying | 2015 Q1 or earlier | 2019 Q3 | 32 months | 89% |
| Tirzepatide + gastric emptying | 2016 Q2 | 2023 Q1 | 25 months | 75% |
| Semaglutide + NAION | 2019 Q4 | 2024 Q1 | 12 months | 49% |
| Tirzepatide + NAION | 2024 Q2 | 2025 Q1 | 2 months | 20% |
| Semaglutide + suicidal ideation | 2023 Q1 | 2023 Q3 | 3 months | 18% |

Most gastric emptying reports describe events that happened **years earlier**, the pattern expected when lawsuits prompt people to report old events (catch-up reporting). Half of the semaglutide NAION reports also arrived a year or more late. Suicidal ideation reports were mostly prompt. Caveats: events before 2015 are counted in 2015 Q1; event dates before a drug's approval come from clinical trials or data entry errors; only cases with a month-level event date are used (about 40%).

![Reporting delay after the event](results/figures/fig16_report_lag.png)

With a Medicare denominator, semaglutide's overall reporting rate *fell* from 311 to 161 per 100,000 claims (2020 to 2024) while gastric-emptying reports per claim rose 8.6-fold (2022 to 2024): event-specific stimulated reporting, measured.

## What I found

Window: reports received 2015-01-01 to 2026-06-30, 15.7 million reports in total (openFDA refresh of 2026-10-28).

1. **The method works.** Known, labelled effects (nausea, vomiting, constipation, gallstones) are disproportionately reported for nearly every drug, under every comparator.
2. **Publicity amplified the gastroparesis signal but did not create it.** Impaired gastric emptying with semaglutide has a reporting odds ratio (ROR) of 93 today, and most of those reports came after 2023, when US litigation began. Yet the signal was already stable in 2018, with just 4 reports, and it stays high against other diabetes drugs (ROR 76).
3. **Optic ischaemic neuropathy (NAION) with semaglutide** is very strongly disproportionate (ROR 93), and stays that way among clinicians (106) and against diabetes drugs (105). It flickered on and off from 2021 and became stable in early 2024, then reports jumped about sevenfold once the first study was published. This is a real reporting signal. Only a proper study can say whether the risk is actually raised.
4. **Some signals are the disease, not the drug.** Against all drugs, hypoglycaemia looks over-reported for every GLP-1 drug. Against DPP-4 and SGLT2 inhibitors it falls *below* 1. Pancreatitis for semaglutide shrinks from 9.1 to 1.8.
5. **Suicidal ideation is inconclusive.** Its direction depends on who reported and which comparator is used.
6. **An untargeted screen is dominated by non-pharmacology**, such as dosing and device errors, poor weight loss, and diabetes itself.

Full walk-through: [docs/04_results_walkthrough.md](docs/04_results_walkthrough.md).

| | |
|---|---|
| ![Heatmap](results/figures/fig2_heatmap_ror.png) | ![Reports per quarter](results/figures/fig3_reports_per_quarter.png) |
| ![Event trends](results/figures/fig6_event_trends.png) | ![Sensitivity](results/figures/fig4_hcp_sensitivity.png) |
| ![Comparator](results/figures/fig7_comparator.png) | ![Time to signal](results/figures/fig8_time_to_signal.png) |
| ![Time to onset](results/figures/fig9_time_to_onset.png) | ![Within class](results/figures/fig10_within_class.png) |
| ![Attention vs reports](results/figures/fig11_attention_vs_reports.png) | ![Exposure adjusted](results/figures/fig12_exposure_adjusted.png) |

## How it works

```
openFDA API ──► report counts ──► 2x2 tables ──► PRR, ROR, 95% CI ──► signal flags ──► figures
 (cached)        (a, n_drug,       (a, b, c, d)    (log-scale CI,       (Evans rule,
                  n_event, N)                       Haldane 0.5 fix)     ROR lower CI > 1)
```

For each drug and event, four totals are downloaded and turned into a 2x2 table:

|  | Event | Other events |
|---|---|---|
| Drug | a | b |
| All other drugs | c | d |

* **PRR** = [a/(a+b)] / [c/(c+d)]
* **ROR** = ad / bc, 95% CI = exp(ln ROR ± 1.96·√(1/a+1/b+1/c+1/d))
* **IC** = log2((a+0.5)/(E+0.5)), where E = (a+b)(a+c)/N, is a Bayesian measure that shrinks small counts. Signal if IC025 > 0
* **Signal** if a ≥ 3 and the lower CI of ROR > 1 (the Evans rule, PRR ≥ 2 with χ² ≥ 4 and a ≥ 3, is also reported)

The same pairs are re-run three ways:

| Check | Question it answers |
|---|---|
| **Health-professional reports only** | Is the signal driven by consumer or lawyer reports (stimulated reporting)? |
| **DPP-4 and SGLT2 inhibitors as comparator** | Is it the GLP-1 drug, or diabetes itself (confounding by indication)? |
| **Cumulative quarter-by-quarter tables** | When would routine monitoring first have flagged it, and did publicity create or only amplify it? |
| **Other GLP-1 drugs as comparator** | Is the signal specific to one drug or shared by the class? |
| **Case review + Weibull time to onset** | Are the cases good quality, is the drug the suspect, are there other explanations, when do events start? |
| **Wikipedia, PubMed, Medicare Part D** | Did attention come first? Did reporting rise faster than use? |
| **Negative-control events** | Does the method also "find" signals and surges for events no one links to these drugs? |
| **Interrupted time series at fixed dates** | Did reporting change exactly when the lawsuit, study or regulator news came out? |
| **Canada Vigilance replication** | Does the signal show up in a different country's database? |

New to this? Start with the [explainer](docs/README.md), which teaches the biology and the statistics step by step.

## Run it yourself

```bash
git clone https://github.com/banavasivinodkumarreddy/faers-glp1-signals.git
cd faers-glp1-signals
conda env create -f environment.yml
conda activate faers-glp1

pytest -q              # 29 tests: 2x2 statistics, IC, time to signal, dedup, change point, Weibull, lead-lag, ITS, segmentation
snakemake -n           # dry run: shows the steps
snakemake -c1          # runs the pipeline (uses the cached API responses)

streamlit run app/streamlit_app.py   # interactive explorer (also deployable on Streamlit Community Cloud)
```

The raw API responses are cached in `data/raw/cache/`, so the pipeline reproduces the exact numbers without network access. To pull fresh data, delete that folder and change the dates in `config/config.yaml`. openFDA allows about 1,000 requests a day without a key; a full fresh run needs about 430. Set `OPENFDA_API_KEY` to go faster. The Canada Vigilance extract (about 360 MB) is downloaded once into `data/raw/canada/`, which is not committed; only the counts are.

## Project layout

```
config/config.yaml          drugs, events, date window, signal thresholds
Snakefile                   the pipeline (fetch → score → figures)
src/openfda.py              small cached openFDA client
src/disproportionality.py   PRR / ROR / CI / chi-square / IC / signal rules
src/validation.py           dedup, change point, Weibull time to onset, within-class ROR
src/timeseries.py           cross-correlation and Granger tests
src/confirmatory.py         interrupted time series (quasi-Poisson) and binary segmentation
src/ebgm.py                 EBGM (FDA MGPS) with a fitted gamma-mixture prior
src/faers_ascii.py          reader and case-level deduplication for the FDA quarterly FAERS files
workflow/scripts/           one script per pipeline step
tests/                      29 unit tests (statistics, deduplication, file reader, app smoke test)
data/processed/             downloaded counts (CSV) and fetch metadata
data/raw/faers_ascii/       reduced quarterly FAERS files (not committed; rebuilt by fetch_faers_quarterly.py)
results/tables/             signal tables (targeted, screen, summary)
results/figures/            sixteen figures
paper/                      protocol, draft manuscript, READUS-PV checklist, co-author outreach
app/streamlit_app.py        interactive explorer
docs/                       plain-language explainer, results, interview Q&A
```

## Limitations (please read)

* **No causation.** FAERS reports are suspicions, not confirmed cases.
* **Only a rough denominator.** FAERS itself has no count of users. Medicare Part D claims give a partial denominator (older adults only, not weight-loss users paying cash), so the per-claim rates are trends, not true risks.
* **Under-reporting and stimulated reporting.** Most events are never reported; media, warnings and lawsuits inflate others. The GLP-1 drugs have had enormous media attention.
* **Weber effect.** Newer drugs (tirzepatide, 2022) are early in their reporting curve; older ones (exenatide, 2005) are late. Cross-drug comparison is not a safety ranking.
* **Confounding by indication.** Partly handled with a DPP-4 and SGLT2 comparator. But semaglutide and tirzepatide are also used for weight loss in people without diabetes, so that comparator fits them less well. A second comparator of weight-loss-only drugs (phentermine, orlistat, lorcaserin, setmelanotide; 14,344 reports) covers that, but it is small, so rare events have few or no comparator cases.
* **Drug role and duplicates.** In the main counts a report counts if the drug is mentioned at all, and openFDA's search cannot tie role to a drug entry. A case-level deduplicated, suspect-only recount of all 85 targeted pairs from the FDA's quarterly files changes one conclusion (semaglutide + alopecia becomes a marginal signal).
* **Single Preferred Terms.** The main tables use single Preferred Terms. A grouped-term check covers the three headline events only, with hand-built groups rather than official MedDRA SMQs (those need a licence).
* **Multiple testing.** 538 pairs were tested. A Benjamini-Hochberg false discovery rate check ([`fdr_all_pairs.csv`](results/tables/fdr_all_pairs.csv)) keeps all 359 ROR signals (largest q 0.029), and even a Bonferroni correction keeps 347, because FAERS counts are large. Multiple testing is therefore not what limits these results; reporting bias is.
* **Approximate EBGM.** The FDA fits the EBGM prior to every drug-event pair in FAERS. The free API cannot give that, so the prior here is fitted to the 538 drug-event cells we have (each drug's 100 most reported events plus the targeted events).
* **Time to signal uses date received** in the main analysis, with a lenient rule. "First flagged" means "first hint". An event-date version is given below; event dates are missing in many reports and can contain typing errors.
* **Pre-approval reports.** Semaglutide and tirzepatide have reports from clinical trials before approval, so some signals appear before launch.
* **Attention and exposure proxies.** Wikipedia and PubMed only approximate attention; monthly series are short and Granger tests are exploratory. Medicare Part D under-represents younger and weight-loss users.
* **Time to onset** is available for 25 to 45% of cases, uses partial dates, and same-day onsets may be data artefacts (a sensitivity analysis drops them).
* **Replication is partly independent.** Manufacturers forward serious Canadian cases to the FDA, so some Canadian reports are also in FAERS. Tirzepatide counts in Canada are small.
* **Protocol timing.** The confirmatory protocol was committed before those analyses ran, but after the exploratory results were public. It is a time-stamped analysis plan, not a prospective registration.
* **Untargeted screen is partial.** Only each drug's 100 most reported events were screened, to fit the free API quota.

## Next steps (roadmap)

Planned improvements, roughly one per day. Each one is a separate commit so the history shows what changed and why.

- [x] Check the FDA references against fda.gov (done Dec 11 2026: NAION warning confirmed, and the January 2026 FDA removal of the suicidality warning added). EMA links still to be re-checked
- [x] Add a citation file (`CITATION.cff`, done Dec 12 2026). A Zenodo DOI can follow once the GitHub to Zenodo link is switched on
- [x] Pin the software environment and rebuild from scratch (done Dec 13 2026, `requirements-lock.txt`). The rebuild on newer pandas exposed an unstable sort in deduplication that kept a different copy of tied reports; it is now deterministic. One extra gastric emptying onset date was kept (median 89 days, n=1,713, was 88, n=1,712); no conclusion changed
- [x] Group related MedDRA terms and re-test the headline signals (done Dec 14 2026, see *Grouped-term check* below)
- [x] Add the FDA's Bayesian measure (EBGM) next to PRR, ROR and IC (done Dec 15 2026, see *EBGM check* below)
- [x] Compare against people on weight-loss drugs to test confounding by indication (done Dec 16 2026, see *Weight-loss drug comparator* below)
- [x] Deduplicate all pairs from the quarterly FAERS files (done Dec 18 2026, see *Full case-level deduplication* below)
- [x] Plain-word explainer and interview answers for the three new checks ([docs/08](docs/08_sensitivity_checks.md), Dec 17 2026)
- [x] App: new *Sensitivity checks* tab for grouped terms, EBGM and the weight-loss comparator, deprecated Streamlit options replaced, and a smoke test (Dec 18 2026)
- [ ] Deploy the Streamlit app (needs a one-time sign-in at share.streamlit.io)

Added Dec 19 2026, from the limitations below:

- [x] Correct for multiple testing (false discovery rate over all 538 pairs; Dec 19 2026)
- [x] Time to signal by event date instead of date received (done Dec 22 2026, see *When events happened versus when they were reported* below; figure 16 added Dec 23; in the manuscript as Figure 5, Dec 24)
- [ ] Re-check the two EMA references on ema.europa.eu
- [x] Repeat the main results on FAERS 2026 Q3 (published by the FDA; done Dec 21 2026, see *Newest quarter* below)
- [x] Update the manuscript with this month's checks: new Methods paragraph, Table 4 and limitations, all marked post hoc (Dec 20 2026)

## Data and licence

Data: U.S. FDA, FAERS via [openFDA](https://open.fda.gov/apis/drug/event/) (openFDA notes its data are not validated and should not be used for medical decisions); Wikimedia pageviews API; NCBI PubMed E-utilities; CMS Medicare Part D Spending by Drug; Health Canada, Canada Vigilance Adverse Reaction Online Database (Open Government Licence, Canada). For FAERS, aggregate counts plus a compact de-identified extract (no narratives) of the reports behind five headline signals are stored. Code: MIT licence.

## What changed

See [`CHANGELOG.md`](CHANGELOG.md) for each change, why it was made and the commit that made it.

## How to cite

GitHub shows a **Cite this repository** button built from [`CITATION.cff`](CITATION.cff). The analysis plan is registered at [osf.io/6ecg4](https://osf.io/6ecg4).

## Author

VINOD KUMAR REDDY BANAVASI, MS Biotechnology, University of South Florida. ORCID [0009-0007-0899-8927](https://orcid.org/0009-0007-0899-8927)
