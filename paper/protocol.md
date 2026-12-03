# Analysis protocol for the confirmatory extensions

**Status.** This protocol was written and committed on 3 December 2026, BEFORE any of the analyses below were run. The Git commit that adds this file is the time stamp. The earlier, exploratory results (disproportionality, cumulative time to signal, single change point, case review, attention models, scorecard) were already public and are not changed by this protocol. Anything that departs from this plan once the analyses run will be listed in the section "Deviations" at the end, never silently.

**Why a protocol.** Disproportionality studies are easy to tune after the fact: choose the events, the window and the threshold that give the nicest story. Writing the rules down first, with decision criteria, makes the four extensions below confirmatory tests rather than more exploration. The protocol can also be registered on OSF (steps in `paper/coauthor_outreach.md`).

## 1. Negative-control events (falsification test)

**Question.** Does the method (change point plus inflation factor) flag events that no one thinks GLP-1 drugs cause? If it does, the "attention inflated these signals" reading of the headline pairs is weakened, because the method would be finding surges anywhere.

**Events (MedDRA preferred terms), fixed now.** LIGAMENT SPRAIN, CONTUSION, INGROWING NAIL, HERPES ZOSTER, SEASONAL ALLERGY, OTITIS MEDIA, ROAD TRAFFIC ACCIDENT, SKIN LACERATION. They were picked because there is no plausible mechanism linking them to GLP-1 receptor agonists and none has been the subject of a regulatory review or media story about these drugs. Known weakness: people prescribed these drugs for weight loss are younger and possibly more active, so injury terms might move a little with the user mix.

**Drugs.** Semaglutide and tirzepatide.

**Analysis.** Exactly the same code as the headline pairs: full-period ROR with 95% CI, cumulative quarterly ROR, single change point on the quarterly share of the drug's reports, fold change and inflation factor.

**Decision rules, fixed now.**
- Expected: no negative control meets the Evans rule (PRR at least 2, chi-square at least 4, at least 3 cases) over the full period.
- Expected: no negative control has a change-point fold change of 5 or more together with an inflation factor of 3.9 or more (3.9 is the smallest inflation factor among the headline pairs).
- If two or more of the 16 drug and event combinations break either rule, the paper will say the change-point method is not specific in these data and will downgrade the attention interpretation.

## 2. Interrupted time series and multiple change points

**Question.** The single change point is chosen by the data, so it may land wherever the surge is. A stronger test uses dates fixed in advance from outside events and asks whether reporting changed at those dates.

**Interruption dates, fixed now, from public events.**

| Pair | Interruption quarter | External event |
|---|---|---|
| Semaglutide, impaired gastric emptying | 2023Q3 | First gastroparesis lawsuits and wide media coverage (late July and August 2023) |
| Tirzepatide, impaired gastric emptying | 2023Q3 | Same |
| Semaglutide, NAION | 2024Q3 | Cohort study in JAMA Ophthalmology (published 3 July 2024) |
| Tirzepatide, NAION | 2024Q3 | Same |
| Semaglutide, suicidal ideation | 2023Q3 | EMA safety committee review announced July 2023 |

**Model.** Quarterly count of reports for the pair, a_t, modelled by a quasi-Poisson regression (Poisson GLM, dispersion estimated from the Pearson chi-square) with the drug's total quarterly reports as the offset:

log E[a_t] = log(n_drug,t) + b0 + b1 t + b2 post_t + b3 (t minus T0) post_t

where t is the quarter index, post_t is 1 from the interruption quarter onward and T0 is the interruption quarter. exp(b2) is the immediate level change in the share of the drug's reports, exp(b3) the change in quarterly trend. Series start in the first quarter with at least 10 reports for the drug, so tirzepatide series start in 2022. The latest quarter is dropped because it is still filling.

**Pre-specified reading.** A level change with 95% CI excluding 1 at the external date supports "attention changed reporting at that moment". A level change that is null at the external date while the data-chosen change point sits elsewhere says the surge has a different cause or timing.

**Multiple change points.** Binary segmentation on the quarterly share, using the same binomial likelihood as the single change point. A split is kept only if it lowers the BIC, meaning twice the log-likelihood gain exceeds 2 log(Q), where Q is the number of quarters in the segment and 2 counts the new share and the split location, AND changes the share by at least 1.5-fold in either direction. Minimum segment 2 quarters, at most 3 change points per pair.

## 3. Deduplicated, suspect-only sensitivity

**Question.** Do duplicates (the same case sent by a firm and a patient, or follow-ups) or reports where the GLP-1 drug was only concomitant drive the headline numbers?

**Analysis.** For the five headline pairs, recompute the ROR with the numerator replaced by the number of deduplicated cases (deduplicated by company case number, then by an age, sex, country, reactions and drugs fingerprint) in which the drug is coded as primary or secondary suspect. Denominators stay as in the main analysis (all roles, not deduplicated). This is deliberately conservative: it shrinks only the numerator, so it biases the ROR toward 1.

**Decision rule.** The headline signal is called robust if the lower 95% bound of the deduplicated, suspect-only ROR stays above 1.

## 4. Replication in a second database

**Question.** Are the main signals specific to FAERS?

**Database.** Canada Vigilance Adverse Reaction Online Database, the public extract from Health Canada. If it cannot be reached from the analysis environment, this is recorded as a deviation and no substitute database is chosen after seeing results.

**Analysis.** Same 2x2 construction and ROR for semaglutide and tirzepatide against the five headline events, over all reports received in the extract, plus the two expected positive controls NAUSEA and VOMITING. Duplicates are removed using the extract's own report links where available.

**Decision rule.** A pair is called replicated if the Canadian ROR has a lower 95% bound above 1. A pair with fewer than 3 Canadian cases is called "not testable", not "not replicated".

## 5. What will be reported regardless of outcome

All four analyses go into the paper and the README whatever they show, including results that weaken the earlier story.

## Deviations

Logged on 3 December 2026, after running the analyses. None changes a decision rule.

1. **Canada Vigilance drug matching.** The protocol did not say how to find a drug in the Canadian files. Reports were matched on the product ingredient table OR the reported drug name containing the ingredient or a brand name (Ozempic, Wegovy, Rybelsus, Mounjaro, Zepbound). Only suspect drugs were counted. The counts were identical with and without the name match.
2. **Canada Vigilance window.** All reports in the extract (data to 31 July 2026) were used, as the protocol says. This is a slightly longer window than FAERS (to 30 June 2026).
3. **Interrupted time series not estimable.** Tirzepatide and NAION had only 2 reports before the July 2024 date. A level change from a rate of almost zero cannot be estimated, so the result is reported as "not estimable" (rule: fewer than 3 reports before the date) rather than as an enormous rate ratio.
4. **Discordant replication.** The protocol defined "replicated" and "not testable" but not the case where Canada shows a signal that FAERS does not. Tirzepatide and suicidal ideation is that case (4 Canadian cases, ROR 4.1, FAERS ROR 0.79). It is labelled "signal in Canada only (discordant)", not as a replication.
5. **Independence of the two databases.** Not foreseen in the protocol: manufacturers send serious Canadian cases to the FDA as foreign reports, so some Canadian cases are also in FAERS. The replication is therefore partly, not fully, independent.
