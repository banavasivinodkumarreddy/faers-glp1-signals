# Did public attention create or amplify safety signals for GLP-1 receptor agonists? A time-resolved disproportionality analysis of FAERS with replication in Canada Vigilance, case-level validation, attention and exposure data

**Author:** Vinod Kumar Reddy Banavasi (ORCID [0009-0007-0899-8927](https://orcid.org/0009-0007-0899-8927)), MS Biotechnology program, Morsani College of Medicine, University of South Florida, Tampa, FL, USA.

**Article type:** Research letter (disproportionality analysis of individual case safety reports), reported following READUS-PV [1] (checklist in the GitHub repository, paper/READUS-PV_checklist.md). Analysis plan for the confirmatory analyses registered on OSF (https://osf.io/6ecg4). Every number is produced by the public pipeline (https://github.com/banavasivinodkumarreddy/faers-glp1-signals) and traceable to a file in `results/tables/`.

**Keywords:** pharmacovigilance; disproportionality analysis; stimulated reporting; GLP-1 receptor agonists; semaglutide; tirzepatide; NAION; FAERS; Canada Vigilance

---

## Abstract

**Background.** GLP-1 receptor agonists (GLP-1 RAs) have drawn intense public, legal and scientific attention since 2023, and spontaneous reporting systems are known to respond to attention ("stimulated reporting"). Whether the resulting disproportionality signals reflect pre-existing pharmacovigilance evidence or attention alone has not been quantified.

**Methods.** Disproportionality analysis of the US FDA Adverse Event Reporting System (FAERS; openFDA, reports received 1 January 2015 to 30 June 2026; 15,710,824 reports) for semaglutide, liraglutide, tirzepatide, dulaglutide and exenatide and 17 pre-specified MedDRA Preferred Terms. We estimated the reporting odds ratio (ROR), proportional reporting ratio and information component (IC025), with three sensitivity analyses (clinician reports only; DPP-4 and SGLT2 inhibitors as comparator; other GLP-1 RAs as comparator). For five headline pairs we rebuilt the 2x2 table cumulatively by quarter, located reporting surges with a binomial change-point test, reviewed 7,375 individual case reports, fitted Weibull time-to-onset models, linked monthly Wikipedia pageviews and PubMed records (lead-lag and Granger tests) and Medicare Part D claims (exposure-adjusted reporting rates), and summarised evidence in a Bradford Hill-style scorecard. Four confirmatory analyses followed a time-stamped protocol: eight negative-control events, interrupted time series at pre-specified external dates with binary-segmentation change points, a deduplicated suspect-only numerator, and replication in Canada Vigilance (1,221,629 deduplicated reports). Post hoc, we grouped related terms, computed the FDA's empirical Bayes geometric mean (EBGM), used weight-loss drugs as a comparator, deduplicated all pairs at case level from the FDA quarterly files (15.8 million cases), and measured the delay from event to report.

**Results.** Impaired gastric emptying with semaglutide was a stable signal from 2018 Q3, six years before a reporting surge in 2024 Q3. The surge multiplied the ROR about fourfold (24.0 before, 93.2 after), and reports per million Medicare claims rose 8.6-fold from 2022 to 2024 while semaglutide's overall reporting rate fell. Optic ischaemic neuropathy (NAION) with semaglutide was weakly disproportionate before its surge (ROR 3.8, lower 95% confidence limit 2.2), was strongly amplified afterwards (ROR 92.7; inflation factor 24), remained disproportionate among clinician reports (ROR 105.6) and against other GLP-1 RAs (ROR 13.5, 95% CI 11.6 to 15.7), and Wikipedia attention predicted NAION reports (Granger p < 0.001). For tirzepatide with NAION and semaglutide with suicidal ideation, no signal existed before the surge. Against diabetes-drug comparators, hypoglycaemia reversed (ROR 0.4 to 0.8 for all GLP-1 RAs). In confirmatory analyses, none of 16 negative-control combinations met the signal rule or showed a surge; reporting share rose at the pre-specified external dates for semaglutide with gastric emptying (level rate ratio 5.8, 95% CI 1.2 to 28.4) and NAION (13.5, 1.5 to 122.1) but not for suicidal ideation (2.6, 1.0 to 6.7), whose rise began in 2022 Q4; all headline signals held with a deduplicated, suspect-only numerator; and semaglutide signals for gastric emptying (ROR 72.7), NAION (ROR 135.9, 20 cases) and suicidal ideation (ROR 3.4) replicated in Canada Vigilance. Post hoc, the semaglutide suicidal ideation signal disappeared when suicidality terms were grouped (ROR 0.92, 0.87 to 0.99) and against weight-loss drugs (1.18, 0.95 to 1.46), and fell just below the EBGM threshold (EB05 1.98), whereas gastric emptying and NAION held in every analysis. Most semaglutide gastric emptying reports arrived more than a year after the event (89%; median 32 months), against 18% for suicidal ideation.

**Conclusions.** Time-resolved disproportionality separates signals that attention amplified (semaglutide and gastric emptying; semaglutide and NAION) from signals that emerged only with attention (tirzepatide and NAION; semaglutide and suicidal ideation). Long reporting delays mark catch-up reporting after litigation, and the semaglutide suicidal ideation signal does not survive grouping of related terms or an obesity-drug comparator, consistent with the FDA's 2026 removal of the suicidality warning. This is hypothesis-generating; it does not measure risk or establish causation.

---

## Introduction

GLP-1 RAs lower glucose and body weight by activating the GLP-1 receptor in pancreas, stomach and brain. Gastrointestinal effects, gallbladder disease and pancreatitis are labelled. Since 2023, impaired gastric emptying (litigation in the United States), NAION (observational studies from 2024 [6]) and suicidal ideation (regulatory reviews from 2023) have received sustained attention. Regulators have since reached different conclusions for these events: the European Medicines Agency (EMA) found that the evidence did not support a causal association with suicidal thoughts (April 2024) [14], and the FDA asked for the suicidal behaviour and ideation warning to be removed from GLP-1 RA weight-management labels after its own review found no increased risk (January 2026) [18]. The EMA also concluded that NAION is a very rare side effect of semaglutide (June 2025) [13], and the US Food and Drug Administration (FDA) required a NAION warning across the GLP-1 RA class (November 2026) [15].

Spontaneous reporting systems detect rare or unexpected reactions early, but reporting rises with media attention, litigation and regulatory communication, and declines with time since launch (the Weber effect [8, 9]). Most published FAERS analyses of GLP-1 RAs report a single, whole-period disproportionality estimate, which cannot distinguish a signal that existed before attention from one created by it. Two recent studies addressed notoriety bias for semaglutide by comparing reports before and after a single date, for panic attacks [17] and for NAION [16]; neither measured attention directly, tested pre-specified dates with interrupted time series, used negative-control events or replicated findings in a second database. Disproportionality analysis of individual case safety reports (ICSRs) is suited to this question because FAERS is updated continuously, covers all marketed products and records the date each report is received.

**Objective.** For five GLP-1 RAs and 17 events, and with all other FAERS drugs, DPP-4 and SGLT2 inhibitors, and other GLP-1 RAs as reference groups, to estimate disproportionality and to test, for five headline drug-event pairs, whether each signal predated its reporting surge, whether measured public and scientific attention preceded reporting, and whether case-level and exposure data supported the signal.

## Methods

**Design.** Disproportionality analysis of ICSRs (case/non-case design), with sensitivity analyses, pre-specified confirmatory analyses (negative controls, interrupted time series, deduplicated suspect-only numerator, replication in a second database), cumulative time-to-signal analysis, change-point analysis, case-by-case review, and linkage to external attention and exposure data.

**Data source.** FAERS via the openFDA drug adverse event API (custodian: US FDA; data refreshed 28 October 2026; extracted 3 December 2026). Reports received 1 January 2015 to 30 June 2026. openFDA is designed to present the latest version of each case. Drugs were identified by the FAERS active substance field (`activesubstancename`), which covered all five GLP-1 RAs; salts were searched explicitly for comparators. Events were coded as MedDRA Preferred Terms. Only aggregate counts were used for disproportionality; a compact de-identified extract was kept for case review.

**Variables.** Exposure: any mention of the drug in a report (count analyses); suspect or interacting role was verified case by case. Reporter type: physician, pharmacist or other health professional versus others. Indication: free text grouped as diabetes, weight management or unknown.

**Statistics.** ROR with 95% CI (log scale), PRR with Yates chi-square, and IC with the closed-form IC025 [4]. Signal: at least 3 reports and lower 95% CI of the ROR above 1; Evans criteria [2] and IC025 > 0 also reported. Haldane correction for zero cells. Sensitivity analyses: (i) clinician reports only; (ii) comparator restricted to reports mentioning a DPP-4 or SGLT2 inhibitor and no GLP-1 RA (204,324 reports); (iii) within-class comparator (other four GLP-1 RAs).

*Time to signal.* Quarterly counts were accumulated from 2015 and the ROR rule applied each quarter; we report the first quarter the rule was met and the first quarter from which it was met continuously ("stable").

*Change points.* For each headline pair, the quarter maximising the binomial likelihood ratio for a change in the share of the drug's reports mentioning the event. The *inflation factor* is the final cumulative ROR divided by the cumulative ROR in the quarter before the change.

*Case review.* All reports for five pairs were downloaded (7,375). Duplicates were removed by manufacturer case number and by a fingerprint of age, sex, country, reactions and drugs (applied only when age and sex were known). We tabulated drug role, reporter, seriousness, outcome, age, sex, indication, and co-reported drugs that can cause or mimic each event (phosphodiesterase-5 inhibitors and amiodarone for NAION; opioids and pramlintide for gastric emptying; antidepressants, antipsychotics, mood stabilisers and drugs with suicidality warnings for suicidal ideation). No formal causality algorithm was applied.

*Time to onset.* Days from first recorded dose to the event date stated in the report narrative, when both were known to at least month precision (missing day set to the 15th). A Weibull distribution was fitted (location 0) and the shape parameter's 95% CI estimated from 500 bootstrap samples [5]. Because same-day onsets may reflect data entry, the fit was repeated without them.

*Attention and exposure.* Monthly English Wikipedia pageviews (user agents) for the condition's article and monthly PubMed records (entry date) matching GLP-1 RA terms and the condition were linked to monthly FAERS counts (2019 to mid 2026). On differenced log(1+x) series we computed cross-correlations (lags -6 to +6 months) and Granger F-tests with 3 lags in both directions (20 tests; Bonferroni threshold 0.0025). Annual Medicare Part D claims (CMS Part D Spending by Drug, 2020 to 2024) provided exposure-adjusted reporting rates.

*Confirmatory analyses.* The following were specified in `paper/protocol.md`, committed to the public repository before they were run (commit 3c3e6c5); deviations are listed in that file.
(i) *Negative controls* [10]: eight events with no plausible link to GLP-1 RAs (ligament sprain, contusion, ingrowing nail, herpes zoster, seasonal allergy, otitis media, road traffic accident, skin laceration) were analysed for semaglutide and tirzepatide with the same ROR, change-point and inflation-factor method. Pre-specified failure: two or more of 16 combinations meeting the Evans criteria, or showing a fold change of 5 or more with an inflation factor of 3.9 or more.
(ii) *Interrupted time series* [11]: quarterly counts for each headline pair were modelled by quasi-Poisson regression with the drug's quarterly reports as offset, and terms for time, a post-interruption level change and a slope change. Interruption quarters were fixed from external events: first gastroparesis lawsuits (2023 Q3), the first NAION cohort study [6] (2024 Q3) and the EMA review of suicidality (2023 Q3). Series began in the first quarter with at least 10 reports for the drug and ended in 2026 Q1. Multiple change points were located by binary segmentation on the binomial share, keeping a split if twice the log-likelihood gain exceeded 2 log(Q) and the share changed at least 1.5-fold (at most three).
(iii) *Deduplicated, suspect-only numerator*: the ROR recomputed with the numerator restricted to deduplicated cases in which the drug was primary or secondary suspect, with unchanged denominators (biased towards the null).
(iv) *Replication*: the Canada Vigilance Adverse Reaction Online Database (Health Canada; extract to 31 July 2026; 1,280,288 reports, 58,659 removed as linked duplicates). Drugs were matched as suspect through the product ingredient table or reported name; events as MedDRA Preferred Terms. A pair was replicated if the Canadian ROR lower bound exceeded 1 with at least 3 cases.

*Additional sensitivity analyses (post hoc, not in the protocol; December 2026).* (v) *Grouped terms*: each headline event re-tested as a hand-built group of related Preferred Terms (a report counted once): gastrointestinal hypomotility (impaired gastric emptying, gastrointestinal hypomotility, ileus, ileus paralytic); ischaemic optic neuropathy (optic ischaemic neuropathy, optic nerve infarction), and a broad version adding optic neuropathy; suicidality (suicidal ideation, suicidal behaviour, suicide attempt, completed suicide, intentional self-injury). Official SMQs were not used because they require a MedDRA licence. (vi) *EBGM*: the Multi-item Gamma Poisson Shrinker [19], with a two-component gamma-mixture prior fitted by maximum likelihood to the 538 drug-event cells available (not the whole database); signal EB05 of 2 or more. (vii) *Weight-loss comparator*: reports mentioning phentermine, orlistat, lorcaserin or setmelanotide and no GLP-1 RA (14,344 reports). (viii) *Case-level deduplication of all pairs*: the FDA quarterly FAERS ASCII files for 2015 Q1 to 2026 Q2 (18.6 million report versions) were reduced to the latest version of each case, with deleted cases removed (15.8 million cases), and all 85 targeted pairs recounted with the drug in a suspect or interacting role. (ix) *Multiple testing*: Benjamini-Hochberg false discovery rate over all 538 pairs, from one-sided Wald tests of log ROR. (x) *Reporting delay*: for deduplicated cases first received in the study window with an event date known to the month (41% of cases), the delay from event to first FDA receipt, and the cumulative ROR rule re-applied with cases placed by event quarter instead of receipt quarter.

*Synthesis.* Ten lines of evidence per pair were mapped to Bradford Hill viewpoints [7] with pre-specified, published rules (`workflow/scripts/score_synthesis.py`).

Software: Python 3, pandas, NumPy, SciPy, Snakemake 9 (exact versions in requirements-lock.txt); 28 unit tests; continuous integration re-runs every analysis on each commit.

## Results

Of 15,710,824 reports, the study drugs were mentioned 417,648 times (tirzepatide 160,954; semaglutide 100,910; dulaglutide 88,293; liraglutide 34,718; exenatide 32,773; a report naming two GLP-1 RAs counts once for each). Positive controls (nausea, vomiting, constipation) were disproportionate for all drugs under every comparator. Against DPP-4 and SGLT2 inhibitors, hypoglycaemia reversed (ROR 0.36 to 0.81) and pancreatitis attenuated (semaglutide 9.1 to 1.8), consistent with confounding by indication.

**Table 1. Headline pairs: disproportionality, time to signal and reporting surge**

| Pair | ROR, all (95% CI) | ROR, clinicians | ROR vs DPP-4/SGLT2 | ROR vs other GLP-1 RAs | Stable signal since | Surge quarter | ROR before surge | Inflation factor |
|---|---|---|---|---|---|---|---|---|
| Semaglutide, impaired gastric emptying | 93.2 (89.5 to 97.0) | 31.5 | 76.2 | 2.9 (2.8 to 3.1) | 2018 Q3 | 2024 Q3 | 24.0 | 3.9 |
| Tirzepatide, impaired gastric emptying | 18.6 (17.7 to 19.6) | 20.6 | 20.3 | 0.41 (0.39 to 0.44) | 2022 Q3 | 2024 Q3 | 15.4 | 1.2 |
| Semaglutide, NAION | 92.7 (85.3 to 100.9) | 105.6 | 104.8 | 13.5 (11.6 to 15.7) | 2024 Q1 | 2024 Q3 | 3.8 | 24.3 |
| Tirzepatide, NAION | 6.7 (5.7 to 7.9) | 23.6 | 11.4 | 0.26 (0.22 to 0.31) | 2025 Q1 | 2025 Q1 | 0.7 (no signal) | 9.0 |
| Semaglutide, suicidal ideation | 2.1 (2.0 to 2.3) | 3.7 | 4.5 | 3.3 (3.0 to 3.6) | 2023 Q3 | 2022 Q4 | 0.6 (no signal) | 3.4 |

*Change points.* Gastric emptying with semaglutide was disproportionate in every quarter from 2018 Q3 (4 reports), long before the 2024 Q3 surge. NAION with semaglutide first met the rule in 2021 Q1 with 3 reports, was intermittently disproportionate, and became stable in 2024 Q1 (9 reports), before the surge. Tirzepatide with NAION and semaglutide with suicidal ideation showed no signal before their surges.

**Table 2. Case review after deduplication**

| Pair | Cases (duplicates removed) | Drug suspect | Clinician reporter | Weight-management use* | Hospitalised | Disabling | Not recovered* | Co-reported alternative cause | Median time to onset (n) | Weibull shape, without same-day onsets (95% CI) |
|---|---|---|---|---|---|---|---|---|---|---|
| Semaglutide, gastric emptying | 3,837 (39) | 99% | 8% | 38% | 60% | 1% | 69% | 8% | 89 d (1,713) | 0.79 (0.75 to 0.82) |
| Tirzepatide, gastric emptying | 1,676 (19) | 97% | 5% | 46% | 50% | 2% | 47% | 7% | 77 d (424) | 0.87 (0.79 to 0.97) |
| Semaglutide, NAION | 829 (43) | 99% | 51% | 43% | 11% | 19% | 92% | 1% | 256 d (294) | 1.13 (1.04 to 1.23) |
| Tirzepatide, NAION | 146 (6) | 99% | 38% | 52% | 9% | 21% | 76% | 0% | 166 d (38) | 0.65 (0.52 to 1.32) |
| Semaglutide, suicidal ideation | 736 (44) | 92% | 48% | 61% | 14% | 6% | 23% | 25% | 23 d (225) | 0.72 (0.65 to 0.81) |

*Among reports where the field was known.

*Attention.* Wikipedia attention to NAION predicted semaglutide NAION reports (Granger p < 0.001; reverse direction p = 0.016), and semaglutide NAION reports predicted later PubMed publications (p = 0.0003). No attention measure predicted gastric emptying or suicidal ideation reports after Bonferroni correction. The English Wikipedia article on NAION itself was created in mid 2024.

*Exposure.* Semaglutide's overall reporting rate fell from 311 to 161 reports per 100,000 Medicare Part D claims between 2020 and 2024, whereas gastric emptying reports rose from 6.6 to 56.5 per million claims (2022 to 2024) and NAION reports from 0.1 to 7.9 per million claims (2023 to 2024).

*Synthesis.* Of ten evidence lines, semaglutide-gastric emptying had 8 supporting and none against; semaglutide-NAION 7 supporting and 1 against (attention-driven reporting); tirzepatide-gastric emptying 7 and 1 (not drug-specific within class); tirzepatide-NAION and semaglutide-suicidal ideation 5 supporting and 3 against each.

*Confirmatory analyses (Table 3).* No negative control met the Evans criteria or showed a surge, although two semaglutide negative controls had a lower ROR bound just above 1 (seasonal allergy 1.64, 95% CI 1.38 to 1.95; road traffic accident 1.26, 1.10 to 1.44), showing that an ROR below 2 can arise from reporting differences alone. The external-date models found a level increase in reporting share for semaglutide with gastric emptying at 2023 Q3 and with NAION at 2024 Q3, and binary segmentation placed a change point exactly at both dates. For semaglutide with suicidal ideation the level change at the EMA review was not significant, and the first change point was 2022 Q4, three quarters earlier, when semaglutide's use for weight management was expanding. Tirzepatide with gastric emptying showed no level change at 2023 Q3 (wide CI, short pre-period), and tirzepatide with NAION was not estimable (2 reports before the date). Restricting the numerator to deduplicated, suspect-only cases changed no conclusion (largest change: semaglutide-NAION ROR 92.7 to 85.5). In Canada Vigilance, all three semaglutide signals and tirzepatide with gastric emptying (5 cases) replicated; tirzepatide with NAION had no Canadian case; and tirzepatide with suicidal ideation showed a Canadian signal (4 cases, ROR 4.1) not seen in FAERS (ROR 0.79), which we report as discordant.

**Table 3. Pre-specified confirmatory analyses**

| Pair | Level change at external date, rate ratio (95% CI) | Change points (binary segmentation) | ROR, deduplicated suspect only (95% CI) | Canada Vigilance ROR (95% CI), cases |
|---|---|---|---|---|
| Semaglutide, gastric emptying | 5.8 (1.2 to 28.4) at 2023 Q3 | 2023 Q3, 2024 Q3, 2025 Q3 | 91.7 (88.1 to 95.4) | 72.7 (54.9 to 96.1), 61 |
| Tirzepatide, gastric emptying | 1.9 (0.1 to 37.5) at 2023 Q3 | 2023 Q3, 2024 Q3, 2025 Q4 (fall) | 18.1 (17.2 to 19.1) | 83.0 (34.0 to 202.6), 5 |
| Semaglutide, NAION | 13.5 (1.5 to 122.1) at 2024 Q3 | 2024 Q3, 2025 Q1, 2025 Q4 | 85.5 (78.5 to 93.0) | 135.9 (80.5 to 229.6), 20 |
| Tirzepatide, NAION | not estimable | 2024 Q2, 2025 Q1 | 6.4 (5.4 to 7.6) | not testable, 0 |
| Semaglutide, suicidal ideation | 2.6 (1.0 to 6.7) at 2023 Q3 | 2022 Q4, 2023 Q2, 2025 Q2 (fall) | 2.0 (1.8 to 2.1) | 3.4 (2.6 to 4.5), 56 |

Negative controls: 0 of 16 drug-event combinations met the Evans criteria or showed a surge (`results/tables/negative_controls.csv`).

*Additional sensitivity analyses (Table 4).* The gastric emptying and NAION signals held in every additional analysis. Semaglutide with suicidal ideation did not: grouped with suicidal behaviour, attempts, completed suicide and self-injury the ROR was 0.92 (0.87 to 0.99); EBGM was 2.1 with EB05 1.98, just below the threshold; and against weight-loss drugs the ROR was 1.18 (0.95 to 1.46). Full case-level deduplication changed the conclusion for one of 85 targeted pairs (semaglutide with alopecia became a borderline signal, lower bound 1.02). All 359 ROR signals had a false discovery rate below 5% (largest q 0.029). Reports of gastric emptying arrived late: for semaglutide the median delay from event to first report was 32 months and 89% of cases were reported more than a year after the event (tirzepatide 25 months, 75%), against 12 months and 49% for semaglutide with NAION and 3 months and 18% for suicidal ideation (Figure 5). Placed by event date, every headline signal appeared earlier than by receipt date (semaglutide gastric emptying 2015 Q1 or before versus 2019 Q3; NAION 2019 Q4 versus 2024 Q1).

**Table 4. Additional sensitivity analyses for semaglutide (post hoc)**

| Analysis | Gastric emptying | NAION | Suicidal ideation |
|---|---|---|---|
| Main ROR (95% CI) | 93.2 (89.5 to 97.0) | 92.7 (85.3 to 100.9) | 2.1 (2.0 to 2.3) |
| Grouped terms, ROR | 41.6 (40.2 to 43.0) | 90.2 (83.0 to 98.0) | 0.92 (0.87 to 0.99) |
| EBGM (EB05 to EB95) | 57.1 (55.6 to 58.6) | 57.9 (54.7 to 61.2) | 2.10 (1.98 to 2.22) |
| ROR vs weight-loss drugs | 71.6 (35.8 to 143.3) | 250 (lower bound 15.6; no comparator cases) | 1.18 (0.95 to 1.46) |
| Full deduplication, suspect only, ROR | 113.3 (108.9 to 118.0) | 112.7 (103.6 to 122.7) | 2.4 (2.2 to 2.6) |

## Discussion

Time-resolved analysis changes the interpretation of the two largest GLP-1 RA signals. The gastric emptying signal for semaglutide existed for six years before the 2024 surge, persisted against diabetes drugs and within class, clustered early after initiation and is mechanistically expected; publicity inflated its magnitude about fourfold, but did not create it. The semaglutide NAION signal was weak but present before the surge, then rose 24-fold in step with measured public attention. Its persistence among clinician reports, its specificity to semaglutide within the class, the absence of co-reported alternative causes, and onset times that did not cluster early after initiation (Weibull shape above 1 once same-day onsets were removed) together with its replication in an independent national database and a reporting increase that began exactly at the first published cohort study, make it the pair most deserving of pharmacoepidemiological follow-up, which is consistent with the EMA's later conclusion that NAION is a very rare side effect of semaglutide [13]. A recent preprint attributed the FAERS NAION signal to notoriety bias [16]; our results agree that attention greatly amplified it, but show a weak signal before the surge that persisted among clinicians and replicated in Canada Vigilance, so notoriety bias alone does not explain it. Our within-class analysis concentrated NAION reporting on semaglutide (ROR 13.5 against other GLP-1 RAs; tirzepatide 0.26), whereas the FDA's warning covers the whole class [15]; spontaneous reports cannot tell whether this reflects a drug-specific effect, the larger and longer semaglutide exposure, or attention focused on semaglutide. In contrast, signals for tirzepatide with NAION and semaglutide with suicidal ideation appeared only alongside attention; for suicidal ideation a quarter of cases also listed a psychiatric medicine or another drug with a suicidality warning and three in five were for weight management, a population with a high background prevalence of depression. Its rise preceded the regulatory review, which fits a change in who was taking the drug better than a response to publicity, and the negative controls show that RORs of this size can arise without a causal link. This agrees with the EMA's conclusion that the evidence does not support a causal association [14] and with the FDA's later request to remove the suicidality warning from GLP-1 RA labels [18].

The long reporting delays for gastric emptying add direct evidence of stimulated reporting: most of these reports describe events from years earlier, the pattern expected when litigation prompts retrospective reporting, whereas suicidal ideation reports were mostly prompt. Two methodological points generalise. First, a whole-period ROR conflates evidence accumulated before and after attention; reporting the pre-surge ROR and the inflation factor makes this explicit. Second, attention can be measured rather than assumed, using public data (Wikipedia, PubMed) and linked to an exposure denominator (Medicare Part D) to show that event-specific reporting rose while overall reporting per prescription fell.

**Limitations.** FAERS cannot measure incidence or establish causation. Under-reporting, duplicates not caught by our rules, and missing data (time to onset available for 25 to 45% of cases) limit precision. Counts used any drug role; case review showed the drug was suspect in at least 92% of cases. MedDRA terms were analysed individually in the main analysis; grouped terms were checked post hoc with hand-built groups, not licensed SMQs. The additional analyses in Table 4 were not pre-registered. DPP-4 and SGLT2 users are older and diabetic, so this comparator fits weight-management use of semaglutide and tirzepatide less well. Wikipedia and PubMed are proxies for attention; monthly series are short and zero-inflated for NAION before 2024, so Granger results are exploratory. Medicare Part D under-represents younger and weight-management users. Same-day onsets and partial dates affect time-to-onset estimates. Multiple comparisons were not adjusted except for the lead-lag tests. Plausibility grades are expert judgement. Disproportionality findings are often over-interpreted as causal in later citations [12]; none of our results should be read as evidence of risk. Canada Vigilance is not fully independent of FAERS, because manufacturers send serious Canadian cases to the FDA as foreign reports, and its tirzepatide counts are small. The protocol was time-stamped on the day the confirmatory analyses were run, after the exploratory results were public, so it guards against choosing analyses by their results but is not a prospective registration. The deduplicated suspect-only analysis covered the five headline pairs only.

**Further study.** Active-comparator new-user cohort studies (for example semaglutide versus SGLT2 inhibitors) in claims or electronic health record data, with ophthalmology-confirmed NAION; replication in VigiBase, EudraVigilance and JADER; and prospective use of change-point monitoring as an early warning for stimulated reporting.

## Declarations

**Funding:** This study received no funding. Neither the author nor his institution received payment or services from a third party for any aspect of the submitted work.

**Competing interests:** The author declares no competing interests. Neither the author nor his institution received payments or services in the past 36 months from a third party that could be perceived to influence, or give the appearance of potentially influencing, the submitted work.

**Ethics:** This study used only openly available, de-identified data (FAERS via openFDA, Canada Vigilance, Wikimedia, PubMed and CMS Medicare Part D aggregate data); ethics approval and consent were not required. All relevant ethical guidelines were followed. No clinical trial is described.

**Data availability:** all code, data extracts, cached API responses, figures and tables at https://github.com/banavasivinodkumarreddy/faers-glp1-signals (MIT licence). The confirmatory analyses followed a protocol committed before they were run (`paper/protocol.md`, commit 3c3e6c5); earlier analyses were exploratory, as the commit history shows. Registered retrospectively on OSF Registries (https://osf.io/6ecg4), as the plan was registered after the analyses ran. Canada Vigilance data are published by Health Canada under the Open Government Licence (Canada).

**Author contributions:** VKRB conceived the study, wrote the analysis code, ran the analyses, interpreted the results and wrote the manuscript, and is responsible for its content.

**Use of AI tools:** An AI assistant (Claude, Anthropic) was used to help write and test the analysis code and to draft and edit text. The author reviewed, checked and takes full responsibility for all code, results and text. All results are reproduced by the public pipeline and its continuous-integration tests.

## References

1. Fusaroli M, Salvo F, Begaud B, et al. The reporting of a disproportionality analysis for drug safety signal detection using individual case safety reports in pharmacovigilance (READUS-PV): development and statement. *Drug Saf.* 2024;47(6):575-584. doi:10.1007/s40264-024-01421-9
2. Evans SJW, Waller PC, Davis S. Use of proportional reporting ratios (PRRs) for signal generation from spontaneous adverse drug reaction reports. *Pharmacoepidemiol Drug Saf.* 2001;10(6):483-486. doi:10.1002/pds.677
3. Rothman KJ, Lanes S, Sacks ST. The reporting odds ratio and its advantages over the proportional reporting ratio. *Pharmacoepidemiol Drug Saf.* 2004;13(8):519-523. doi:10.1002/pds.1001
4. Norén GN, Hopstadius J, Bate A. Shrinkage observed-to-expected ratios for robust and transparent large-scale pattern discovery. *Stat Methods Med Res.* 2013;22(1):57-69. doi:10.1177/0962280211403604
5. Cornelius VR, Sauzet O, Evans SJW. A signal detection method to detect adverse drug reactions using a parametric time-to-event model in simulated cohort data. *Drug Saf.* 2012;35(7):599-610. doi:10.2165/11599740-000000000-00000
6. Hathaway JT, Shah MP, Hathaway DB, et al. Risk of nonarteritic anterior ischemic optic neuropathy in patients prescribed semaglutide. *JAMA Ophthalmol.* 2024;142(8):732-739. doi:10.1001/jamaophthalmol.2024.2296
7. Hill AB. The environment and disease: association or causation? *Proc R Soc Med.* 1965;58(5):295-300. doi:10.1177/003591576505800503
8. Weber JCP. Epidemiology of adverse reactions to nonsteroidal antiinflammatory drugs. *Adv Inflamm Res.* 1984;6:1-7.
9. Hoffman KB, Dimbil M, Erdman CB, Tatonetti NP, Overstreet BM. The Weber effect and the United States Food and Drug Administration's Adverse Event Reporting System (FAERS): analysis of sixty-two drugs approved from 2006 to 2010. *Drug Saf.* 2014;37(4):283-294. doi:10.1007/s40264-014-0150-2
10. Lipsitch M, Tchetgen Tchetgen E, Cohen T. Negative controls: a tool for detecting confounding and bias in observational studies. *Epidemiology.* 2010;21(3):383-388. doi:10.1097/EDE.0b013e3181d61eeb
11. Bernal JL, Cummins S, Gasparrini A. Interrupted time series regression for the evaluation of public health interventions: a tutorial. *Int J Epidemiol.* 2017;46(1):348-355. doi:10.1093/ije/dyw098
12. Bernardeau C, et al. Are causal statements reported in pharmacovigilance disproportionality analyses using individual case safety reports exaggerated in related citations? A meta-epidemiological study. *Drug Saf.* 2025;48(6):679-688. doi:10.1007/s40264-025-01524-x
13. European Medicines Agency. PRAC concludes eye condition NAION is a very rare side effect of semaglutide medicines Ozempic, Rybelsus and Wegovy. 6 June 2025. https://www.ema.europa.eu/en/news/prac-concludes-eye-condition-naion-very-rare-side-effect-semaglutide-medicines-ozempic-rybelsus-wegovy
14. European Medicines Agency. Meeting highlights from the Pharmacovigilance Risk Assessment Committee (PRAC) 8-11 April 2024. 12 April 2024. https://www.ema.europa.eu/en/news/meeting-highlights-pharmacovigilance-risk-assessment-committee-prac-8-11-april-2024
15. US Food and Drug Administration. FDA requires safety labeling changes for glucagon-like peptide-1 receptor agonists (GLP-1 RAs) due to potential increased risk of rare but serious eye condition. Drug Safety Communication, 9 November 2026. https://www.fda.gov/drugs/drug-safety-communications/fda-requires-safety-labeling-changes-glucagon-peptide-1-receptor-agonists-glp-1-ras-due-potential
16. Jiang J, Hu D, Li X, et al. Semaglutide and nonarteritic anterior ischemic optic neuropathy: notoriety bias or true ocular toxicity? *medRxiv* [preprint]. Posted 8 September 2026. https://www.medrxiv.org/content/10.64898/2026.09.06.26362369v1
17. Melamed B, Parsi-Zahabi M, Omrani MA, et al. Semaglutide and panic attacks: active-comparator disproportionality analysis, temporal assessment of notoriety bias and evidence triangulation in post-marketing pharmacovigilance. *Pharmacoepidemiol Drug Saf.* 2026;35(11):e70517. doi:10.1002/pds.70517
18. US Food and Drug Administration. FDA requests removal of suicidal behavior and ideation warning from glucagon-like peptide-1 receptor agonist (GLP-1 RA) medications. Drug Safety Communication, 13 January 2026. https://www.fda.gov/drugs/drug-safety-communications/fda-requests-removal-suicidal-behavior-and-ideation-warning-glucagon-peptide-1-receptor-agonist-glp
19. DuMouchel W. Bayesian data mining in large frequency tables, with an application to the FDA spontaneous reporting system. Am Stat. 1999;53(3):177-190. doi:10.1080/00031305.1999.10474456

## Figures

![Figure 1](../results/figures/fig8_time_to_signal.png)

**Figure 1.** Time to signal for all targeted drug-event pairs. For each pair, the quarter in which the cumulative reporting odds ratio first met the signal rule (at least 3 reports and lower 95% CI above 1); filled markers, flagged continuously from then on; hollow markers, flagged and later unflagged; no marker, not flagged by June 2026.

![Figure 2](../results/figures/fig15_interrupted_time_series.png)

**Figure 2.** Interrupted time series. Share of each drug's reports mentioning the event by quarter; dashed line, pre-specified external date; dotted lines, change points found by binary segmentation; inset, level change rate ratio (95% CI).

![Figure 3](../results/figures/fig14_negative_controls_replication.png)

**Figure 3.** (A) Negative-control events for semaglutide and tirzepatide. (B) Reporting odds ratios in FAERS (filled) and Canada Vigilance (open).

![Figure 4](../results/figures/fig13_evidence_scorecard.png)

**Figure 4.** Evidence scorecard: ten lines of evidence per headline pair mapped to Bradford Hill viewpoints.

![Figure 5](../results/figures/fig16_report_lag.png)

**Figure 5.** Reporting delay. Share of deduplicated cases (drug as suspect) first reported to the FDA more than 12 months after the event, with the median delay and number of cases with a month-level event date.
