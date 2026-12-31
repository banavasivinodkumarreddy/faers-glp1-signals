# Changelog

What changed and why, newest first. Every result is reproducible from the
commit named; dates are commit dates (UTC).

## December 2026: trying harder to break the signals

### Findings that changed or were added
- **Suicidal ideation with semaglutide does not survive three post hoc checks**: grouped with
  suicidal behaviour, attempts, completed suicide and self-injury (ROR 0.92), against weight-loss
  drugs (1.18, CI includes 1) and by the FDA's EBGM rule (EB05 1.98, just under 2). (1c37049, 4ac1e9b, a7639de)
- **Catch-up reporting measured directly**: 89% of semaglutide gastric emptying cases were first
  reported more than a year after the event (median 32 months), against 18% for suicidal ideation. (fb38620, dbbd53e)
- **Gastric emptying and NAION hold everywhere**: grouped terms, EBGM, weight-loss comparator,
  full case-level deduplication (ROR 113 and 113) and the newest FDA quarter, 2026 Q3. (3c4d698, e86001b)
- **Multiple testing is not the weak point**: all 359 ROR signals pass a 5% false discovery rate. (4f7158e)

### Data and methods
- Full case-level deduplication from the FDA quarterly FAERS files, 2015 Q1 to 2026 Q3
  (18.6 million report versions to 15.8 million cases). (3c4d698)
- EBGM (DuMouchel gamma-mixture prior), grouped MedDRA terms, weight-loss-drug comparator,
  Benjamini-Hochberg FDR, event-date time to signal. (4ac1e9b, 1c37049, a7639de, 4f7158e, fb38620)
- All of these are post hoc, not in the registered protocol, and labelled so in the manuscript. (04172ca)

### Fixes
- Deduplication kept a different copy of reports tied on receive date depending on the pandas
  version; now deterministic (median time to onset 88 to 89 days, no conclusion changed). (6655000)
- README wrongly said there was no denominator; Medicare Part D is used. (5be0e63)
- FDA NAION citation corrected against fda.gov; the January 2026 FDA removal of the suicidality
  warning added as a reference. (c232669)
- Reader handles the reissued 2018 Q1 `*_new` files. (3c4d698, test in 2446339)

### Reproducibility and documentation
- Exact package versions in `requirements-lock.txt`; clean rebuild verified. (6655000)
- `CITATION.cff`, READUS-PV checklist updated, plain-word explainer `docs/08`, app tab and smoke
  test; tests grew from 22 to 29. (4d0f341, b374c36, 7fd58b8, b21838f)

## Earlier (November to early December 2026)
Pipeline, disproportionality analysis, signal validation, pre-registered confirmatory analyses
(negative controls, interrupted time series, Canada Vigilance replication), OSF registration
and manuscript. See the git history before 5be0e63.
