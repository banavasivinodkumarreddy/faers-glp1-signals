# More ways to try to break a signal (December 2026)

After the confirmatory tests, three further checks were added, one per day.
Each asks a different "what if the signal is an artefact?" question. The
numbers below are for semaglutide, from all FAERS reports 2015 to mid-2026.

## 1. What if the signal depends on which word was used? (grouped terms)

**The problem.** FAERS codes each side effect with a MedDRA Preferred Term.
One clinical idea can be split over several terms: a slow gut can be coded
"Impaired gastric emptying", "Gastrointestinal hypomotility", "Ileus" or
"Ileus paralytic". Suicidality can be coded as thoughts (ideation), behaviour,
attempt, completed suicide or self-injury. Testing one term can overstate or
understate the picture.

**What was done.** Each headline event was re-tested as a group: a report
counts once if it has any term in the group. The groups are hand-built from
the official term names, not the official MedDRA SMQs, which need a licence.

**Result.**

| Group | Single term ROR | Grouped ROR |
|---|---|---|
| Slow gut (4 terms) | 93 | 42 |
| Ischaemic optic neuropathy (2 terms) | 93 | 90 |
| Suicidality and self-harm (5 terms) | 2.1 | 0.92 |

**What it means.** The gut and eye signals stay huge. The suicidality signal
disappears once acts are counted with thoughts. The excess is in reports of
*thoughts* only, which is what you would expect if publicity made people
report thoughts they would not otherwise have mentioned.

## 2. What if a different statistic gives a different answer? (EBGM)

**The problem.** ROR has no protection against small numbers: three reports
where one is expected gives a big ROR by chance. The FDA's own screening uses
the Empirical Bayes Geometric Mean (EBGM), which "shrinks" small counts
towards the average.

**How EBGM works, in plain words.** For every drug-event pair, compare the
reports seen with the reports expected if drug and event were unrelated.
Then ask: given what all the *other* pairs look like, what is a sensible
estimate for this one? A pair with thousands of reports keeps its own value;
a pair with a handful is pulled towards the middle. The signal rule is that
the lower 5% limit (EB05) is at least 2, stricter than "ROR lower limit above 1".

**Result.** Gastric emptying EBGM 57 (EB05 56), NAION 58 (EB05 55),
suicidal ideation 2.1 (EB05 1.98, just below the rule). 53 of the 67 pairs
flagged by ROR are also flagged by EBGM.

**Caveat.** The FDA fits EBGM to every pair in FAERS. The free API cannot
give that, so here it is fitted to the 538 pairs available. With large
counts this makes little difference.

## 3. What if it is the patients, not the drug? (weight-loss comparator)

**The problem.** Confounding by indication: people prescribed a drug differ
from everyone else. Comparing with diabetes drugs helps for diabetes, but
semaglutide and tirzepatide are now widely used for weight loss, and people
with obesity have higher background rates of depression.

**What was done.** Compare with reports for drugs used *only* for weight
loss (phentermine, orlistat, lorcaserin, setmelanotide; 14,344 reports with
no GLP-1 drug).

**Result.** Gastric emptying ROR 72 (36 to 143). NAION: no NAION reports at
all for the weight-loss drugs (lower limit 16). Suicidal ideation ROR 1.18
(0.95 to 1.46), no signal.

**Caveat.** The comparator is small, so rare events have zero or few
comparator cases and wide intervals.

## Putting it together

| Check | Gastric emptying | NAION | Suicidal ideation |
|---|---|---|---|
| Grouped terms | holds | holds | gone |
| EBGM | holds | holds | just below rule |
| Weight-loss comparator | holds | holds | gone |

Two signals survive every attempt to break them; one does not. This matches
the regulators: the FDA added a class-wide NAION warning in November 2026 and
removed the suicidality warning in January 2026.

## Interview questions

**Why not just use the official MedDRA SMQs?** They need a MedDRA licence. Hand-built
groups are transparent and listed in `config/config.yaml`; with a licence the
same code would take an SMQ term list.

**Why is EBGM smaller than ROR for the same pair?** EBGM compares with all
reports; ROR compares with reports *without* the drug. When a drug is a big
share of the reports of an event, the "all reports" baseline is higher, so
EBGM is lower. The ranking of pairs is the same.

**A comparator has zero cases. What then?** Add 0.5 to every cell (the
Haldane correction) so the ROR can be computed, flag the row, and read only
the lower limit, which is the conservative part of the estimate.

**Does a signal surviving all checks prove causation?** No. It makes
artefacts (word choice, small numbers, patient mix, publicity) less likely
explanations. Causation needs studies with a known number of users, such as
cohort studies in health records.

## Later additions (late December 2026)

### 4. What if duplicates inflate the counts? (full case-level deduplication)

**The problem.** One patient's case can be sent several times (first report,
follow-ups, the same case from a doctor and a manufacturer). openFDA shows
one record per report but does not merge follow-ups of the same case.

**What was done.** The FDA's quarterly FAERS files carry a case number and a
version. All 47 quarters from 2015 to September 2026 were downloaded, only
the latest version of each case was kept, and cases the FDA deleted were
removed: 18.6 million report versions became 15.8 million cases. Every pair
was then recounted with the drug listed as a *suspect*, not just mentioned.

**Result.** 84 of 85 pairs reach the same conclusion. The headline ROR values
rise slightly (semaglutide gastric emptying 93 to 113), because dropping
"mentioned but not suspected" reports removes noise.

### 5. What if one of hundreds of tests is a fluke? (false discovery rate)

538 pairs were tested. The Benjamini-Hochberg method asks: among everything
flagged, what share could be false alarms? All 359 signals pass at 5%, and
347 pass even Bonferroni. With millions of reports, chance is not the issue;
bias is.

### 6. When did the events actually happen? (reporting delay)

Each case has the date it reached the FDA and, in about 40% of cases, the
month the event happened. For semaglutide gastric emptying the median delay
was **32 months** and 89% were reported more than a year late; for
suicidal ideation it was 3 months and 18%. Reports of old events arriving
in bulk are the fingerprint of *catch-up reporting*, here most likely
prompted by lawsuits.

### More interview questions

**Why keep the latest case version, not the first?** Follow-ups add or
correct information (outcome, drugs, dates); the FDA recommends the latest.

**Why did ROR go up after deduplication?** The suspect-only count removes
reports where the drug was only a bystander, which dilute the signal.

**Does a long reporting delay mean the signal is false?** No. It means many
reports were prompted by something outside medicine, so the *size* of the
signal is inflated. The gastric emptying signal was already present before
the lawsuits.

**What is the weakness of event dates?** They are missing in most reports,
can be typed wrongly, and events before a drug's approval come from trials
or errors. That is why they are a sensitivity analysis, not the main one.
