# Part 7. Confirmatory tests: trying to prove yourself wrong

Parts 1 to 6 explored the data. Exploration is useful, but it has a weakness: if you look at enough things, some will look interesting by chance, and it is tempting to keep the analyses that tell a good story. This part explains four tests that were **written down before they were run**, each with a rule saying what result would count against the story.

## Step 1. Write the plan first (the protocol)

`paper/protocol.md` lists the events, dates, models and decision rules. It was committed to GitHub (commit 3c3e6c5) before any of the four analyses ran, so anyone can check the order. Anything that changed later is listed under "Deviations" in the same file.

> **Interview line.** "I pre-specified the confirmatory analyses in a protocol committed before running them, with explicit decision rules, and I log every deviation. That separates confirmation from exploration."

Honest caveat: the plan was written after the exploratory results were public, so it is a time-stamped analysis plan, not a true prospective registration. Say that if asked.

## Step 2. Negative controls: can the method find things that are not there?

**Idea.** Pick events that no one thinks GLP-1 drugs cause, such as ligament sprain, herpes zoster, otitis media or road traffic accidents. Run them through exactly the same method. If the method finds big "signals" or "surges" for these too, it is picking up noise or bias, not pharmacology.

This borrows from epidemiology, where a negative-control outcome is used to detect hidden bias (Lipsitch and colleagues, 2010).

**Result.** None of the 16 drug and event combinations met the signal rule (Evans) or showed a surge. Two semaglutide controls (seasonal allergy, ROR 1.6; road traffic accident, ROR 1.3) had a lower confidence limit just above 1. That is a useful lesson: an ROR below about 2 can come from differences in who reports, with no drug effect at all. Keep that in mind for semaglutide and suicidal ideation (ROR 2.1).

## Step 3. Interrupted time series: did reporting change at a known date?

The change-point test in Part 6 lets the data choose the date of the jump. That is a bit circular: it will always find the biggest jump. A stronger question is: *did reporting change at a date chosen in advance from outside events?*

The dates:

| Pair | Date | Outside event |
|---|---|---|
| Gastric emptying | 2023 Q3 | First US gastroparesis lawsuits and media coverage |
| NAION | 2024 Q3 | First cohort study in JAMA Ophthalmology |
| Suicidal ideation | 2023 Q3 | EMA safety review announced |

**The model, in words.** For each quarter, count the reports for the pair. Expect that count to be proportional to the drug's total reports that quarter (this is the *offset*). Then let the share follow a straight line over time, and allow two changes at the date: a sudden jump (*level change*) and a change in the line's steepness (*slope change*).

```
log(expected reports) = log(drug's reports) + b0 + b1 × time + b2 × after + b3 × time since date
```

`exp(b2)` is the level change: 5.8 means the share of reports jumped 5.8 times at the date. The model is a *quasi-Poisson* regression. Plain Poisson assumes the spread of counts equals their mean; real report counts swing far more (by 5 to 17 times here), so the confidence intervals are widened by that factor. That is why the intervals are wide.

**Binary segmentation** looks for up to three change points. Split the series at its strongest jump, then look for further jumps inside each piece. A split is kept only if it improves the fit by more than a penalty (BIC) and the share changes at least 1.5-fold.

**Results.**
* Gastric emptying and NAION with semaglutide: a clear jump at the pre-set date, and binary segmentation found a change point at exactly that quarter. Strong evidence that the outside event changed reporting.
* Suicidal ideation with semaglutide: no significant jump at the EMA date, and the first change point is 2022 Q4, nine months earlier. The rise started as more people took semaglutide for weight loss, before the regulator spoke. That fits a change in *who* takes the drug better than a publicity effect.
* Tirzepatide with NAION: only 2 reports before the date, so a jump from almost zero cannot be estimated. Reported as "not estimable" rather than as a silly number.

## Step 4. Deduplicated, suspect-only recount

The main counts include any mention of the drug and may include duplicates. For the five headline pairs we recounted with only deduplicated cases where the GLP-1 drug was a **suspect**. Denominators stayed the same, which pushes the ROR towards 1, so if the signal survives, it is robust. Every signal survived; the biggest drop was semaglutide and NAION, ROR 93 to 85.

## Step 5. Replication in a second country

A signal that only exists in one database could be a quirk of that database. Health Canada publishes its whole adverse reaction database (Canada Vigilance, 1.2 million reports after removing linked duplicates). We built the same 2x2 tables there.

* Semaglutide with gastric emptying (ROR 73), NAION (ROR 136, 20 cases) and suicidal ideation (ROR 3.4) replicated.
* Tirzepatide with gastric emptying replicated on only 5 cases.
* Tirzepatide with NAION had no Canadian case, so it is "not testable" (not "not replicated").
* Tirzepatide with suicidal ideation had a Canadian signal (4 cases) but none in FAERS. Reported as discordant, not as a replication.

Caveat: companies forward serious Canadian cases to the FDA, so the two databases overlap a little. The replication is partly, not fully, independent.

## What changed in the story

| Pair | Before these tests | After |
|---|---|---|
| Semaglutide + gastric emptying | Old signal amplified by attention | Same, now with a measured jump at the lawsuit date and replication in Canada |
| Semaglutide + NAION | Weak signal amplified 24-fold | Same, plus a jump exactly at the first study and a strong Canadian replication. Still the pair most worth a proper study |
| Semaglutide + suicidal ideation | Emerged with attention | Rise began **before** the regulatory review; the size of the ROR is within the range negative controls can reach. Most likely user mix, not publicity or a drug effect, but FAERS cannot settle it |
| Tirzepatide + NAION | Emerged with attention | Too few reports to test the date or to replicate |

## Interview questions

**Why use negative controls in pharmacovigilance?** To check the method's specificity. If events with no plausible link also light up, the method or the data carry bias.

**What is an interrupted time series?** A regression on a time series with terms for the trend before a fixed date and for the change in level and slope after it. With an offset it models a rate or share, not raw counts.

**Why quasi-Poisson rather than Poisson?** Report counts are overdispersed. Quasi-Poisson keeps the Poisson estimates but scales the standard errors by the estimated dispersion.

**Why is the Canadian result not fully independent?** Manufacturers send serious foreign cases to the FDA, so some Canadian cases also sit in FAERS.
