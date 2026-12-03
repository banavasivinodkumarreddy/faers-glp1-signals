# Part 6. From signal detection to signal validation

Parts 3 and 4 *detected* signals: pairs reported more often than expected. In a real drug-safety team that is only step one. The next step is **validation**: is there enough in the evidence to take the signal forward to a full assessment? This part explains each validation method used in the repo, in plain words.

## 6.1 Look at the cases, not just the counts

For five headline pairs, every individual report was downloaded (7,375 reports). Only a compact extract is stored: dates, reporter type, seriousness, age band, sex, why the drug was used, which drugs were listed and in which role.

| Check | Why it matters |
|---|---|
| **Remove duplicates** | The same case can arrive twice. We drop repeats with the same manufacturer case number, then repeats with the same "fingerprint" (age, sex, country, all reactions, all drugs). Cases missing age or sex are never merged, to avoid merging strangers |
| **Drug as suspect** | A report counts in the disproportionality table even if the GLP-1 drug was only "also taking". In the cases we can check the role directly. This fixes a limitation of the count-based analysis |
| **Who reported** | Clinician reports are usually better documented than consumer or legal reports |
| **Why the drug was used** | Diabetes vs weight loss. The two groups differ in age, illnesses and other medicines |
| **Other drugs that could explain it** | For NAION: erectile dysfunction drugs (sildenafil and similar) and amiodarone. For slowed stomach emptying: opioids. For suicidal ideation: antidepressants and other drugs with suicidality warnings, which also hint at pre-existing mental illness |

## 6.2 Time to onset and the Weibull shape

If a drug causes an event, cases often appear in a typical time window after starting it. Background events that would have happened anyway have no reason to cluster.

We take days from first dose to the event (only when both dates are known to at least the month) and fit a **Weibull distribution**. Its *shape* parameter tells you how risk changes over time:

* shape **below 1**: risk is highest early and then falls (events cluster soon after starting)
* shape **about 1**: constant risk, what random background events look like
* shape **above 1**: risk builds up over time

A bootstrap (refitting on 500 resampled data sets) gives a 95% interval for the shape. This method was proposed for pharmacovigilance by Cornelius and colleagues (2012).

Caveat: spontaneous reports are biased toward early events (people link an event to a drug more easily if it starts soon after), so a shape below 1 is supportive but not decisive.

## 6.3 Within-class comparison

All five drugs share the same receptor target, are used for similar reasons, and share much of the same news coverage. Comparing **one GLP-1 drug against the other four** cancels much of the confounding by indication and class-wide publicity. If one drug still stands out, the signal is more likely drug-specific. If none does, it is more likely a class effect (or nothing at all).

## 6.4 Finding the reporting surge automatically

Instead of guessing when publicity started, a **change-point test** finds it. For each quarter, it asks: if the share of a drug's reports that mention this event were one value before this quarter and another after, how much better does that fit than one value throughout? The quarter with the biggest improvement (a binomial likelihood-ratio statistic) is the change point.

Then the key question: **was there already a signal just before the surge?**

* Yes: publicity **amplified** an existing signal.
* No: the signal **emerged with** the surge. That doesn't mean it is false, but it cannot be separated from attention using FAERS alone.

The *inflation factor* is the ROR today divided by the ROR just before the surge.

## 6.5 Measuring attention directly

Instead of saying "there was media attention", we measure it:

* **Wikipedia pageviews** per month for the condition's article (how much the public was reading).
* **PubMed records** per month that mention GLP-1 drugs together with the condition (how much the scientific community was publishing).

Two analyses test whether attention moves before reports:

* **Cross-correlation** of month-to-month changes at lags from -6 to +6 months. A peak at a positive lag means attention changes first.
* **Granger test**: does knowing last months' attention improve the prediction of this month's reports, beyond what last months' reports already tell you? It is run in both directions. "Granger-causes" means "helps predict", not "causes".

Both work on differenced log counts so that two series which merely grow over time do not look related.

## 6.6 Adding a denominator

FAERS has no denominator. Medicare Part D publishes how many prescriptions (claims) it paid for each drug every year. Dividing FAERS reports by claims gives **reports per 100,000 claims**. If reports rose only because more people used the drug, this rate would stay flat.

Caveat: Medicare mostly covers people over 65, and by law excludes most weight-loss-only prescriptions, so Wegovy and Zepbound use is largely missing. Use these rates for trends, not as true incidence.

## 6.7 Putting it together: the evidence scorecard

Each headline signal gets one row of verdicts (supports, mixed, against), loosely following the **Bradford Hill viewpoints** used in epidemiology to weigh causation:

| Viewpoint | Line of evidence in this repo |
|---|---|
| Strength | ROR and IC025 |
| Consistency | Clinician-only reports, diabetes-drug comparator |
| Specificity | Within-class comparison |
| Temporality | Signal present before the surge, attention lead-lag, time to onset |
| Coherence | Case quality, other drugs that could explain the event |
| Plausibility | Mechanism (expert judgement, written in `config/config.yaml`) |

The rules are simple and written out in `workflow/scripts/score_synthesis.py` so anyone can challenge a threshold. A scorecard **ranks signals for further study**. It does not prove or disprove causation.

Next: [Part 7. The research manuscript](../paper/manuscript.md)
