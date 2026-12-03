# GLP-1 drug safety signals in FAERS

Which side effects are reported **more often than expected** for five GLP-1 receptor agonists (semaglutide, liraglutide, tirzepatide, dulaglutide, exenatide) in the FDA Adverse Event Reporting System, and how much of that is real pharmacology versus who reported it and when?

This is a reproducible pharmacovigilance project built only on **public data** (openFDA). It computes the two standard disproportionality measures, **PRR** and **ROR**, with 95% confidence intervals, checks them against known side effects, and stress-tests them for reporting bias.

> **Not medical advice.** A disproportionality signal means an event is reported more often than expected. It is not a risk estimate and does not show that a drug causes anything.

![Forest plot of reporting odds ratios](results/figures/fig1_forest_targeted.png)

## What I found

Window: reports received 2015-01-01 to 2026-06-30, 15.7 million reports in total (openFDA refresh of 2026-10-28).

1. **The method works.** Known, labelled effects (nausea, vomiting, constipation, pancreatitis, gallstones) are disproportionately reported for nearly every drug.
2. **The biggest signals carry the clearest fingerprint of publicity.** Impaired gastric emptying with semaglutide has a reporting odds ratio of 93, but those reports barely existed before 2023, came in bursts, and were mostly not from health professionals. Keeping only clinician reports cuts the ROR to 31. US gastroparesis litigation began in 2023.
3. **Optic ischaemic neuropathy (NAION) with semaglutide** is very strongly disproportionate (ROR 93) and stays that way among clinicians (ROR 106). Reports start in mid 2024, after the first published study raised the question. A real reporting signal, timed by publicity. Only a proper study can say whether risk is raised.
4. **Suicidal ideation is inconclusive.** The direction flips for tirzepatide depending on who reported.
5. **An untargeted screen is dominated by non-pharmacology**: dosing and device errors, poor weight loss, and diabetes itself. A human has to sort these out.

Full walk-through: [docs/04_results_walkthrough.md](docs/04_results_walkthrough.md).

| | |
|---|---|
| ![Heatmap](results/figures/fig2_heatmap_ror.png) | ![Reports per quarter](results/figures/fig3_reports_per_quarter.png) |
| ![Event trends](results/figures/fig6_event_trends.png) | ![Sensitivity](results/figures/fig4_hcp_sensitivity.png) |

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
* **Signal** if a ≥ 3 and the lower CI of ROR > 1 (also reports the Evans rule: PRR ≥ 2, χ² ≥ 4, a ≥ 3)

Two strata are analysed: **all reports**, and **health-professional reports only** (a check on stimulated reporting). New to this? Start with the [explainer](docs/README.md), which teaches the biology and the statistics step by step.

## Run it yourself

```bash
git clone https://github.com/banavasivinodkumarreddy/faers-glp1-signals.git
cd faers-glp1-signals
conda env create -f environment.yml
conda activate faers-glp1

pytest -q              # checks the statistics against a hand-worked example
snakemake -n           # dry run: shows the steps
snakemake -c1          # runs the pipeline (uses the cached API responses)

streamlit run app/streamlit_app.py   # optional interactive explorer
```

The raw API responses are cached in `data/raw/cache/`, so the pipeline reproduces the exact numbers without network access. To pull fresh data, delete that folder and change the dates in `config/config.yaml`. openFDA allows about 1,000 requests a day without a key; a full fresh run needs about 400. Set `OPENFDA_API_KEY` to go faster.

## Project layout

```
config/config.yaml          drugs, events, date window, signal thresholds
Snakefile                   the pipeline (fetch → score → figures)
src/openfda.py              small cached openFDA client
src/disproportionality.py   PRR / ROR / CI / chi-square / signal rules
workflow/scripts/           one script per pipeline step
tests/                      unit tests for the statistics
data/processed/             downloaded counts (CSV) and fetch metadata
results/tables/             signal tables (targeted, screen, summary)
results/figures/            the six figures
app/streamlit_app.py        interactive explorer
docs/                       plain-language explainer, results, interview Q&A
```

## Limitations (please read)

* **No causation.** FAERS reports are suspicions, not confirmed cases.
* **No denominator.** We do not know how many people used each drug, so no rates or risks.
* **Under-reporting and stimulated reporting.** Most events are never reported; media, warnings and lawsuits inflate others. The GLP-1 drugs have had enormous media attention.
* **Weber effect.** Newer drugs (tirzepatide, 2022) are early in their reporting curve; older ones (exenatide, 2005) are late. Cross-drug comparison is not a safety ranking.
* **Confounding by indication.** The comparator is "all other drugs", so diabetes and obesity related events look disproportionate. A diabetes-drug comparator would be better.
* **Drug role is ignored.** A report counts if the drug is mentioned at all, whether as suspect or concomitant. openFDA's search cannot tie role to a specific drug entry.
* **Duplicates.** Some cases may appear more than once from different sources. No extra deduplication was done.
* **Single Preferred Terms.** Related terms (for example "Ileus" and "Ileus paralytic") are analysed separately, not grouped into MedDRA SMQs.
* **Multiple testing.** Many pairs were tested with no correction. Expect some false signals.
* **Frequentist ratios only.** No Bayesian shrinkage (EBGM, IC), which would temper ratios from small counts.
* **Untargeted screen is partial.** Only each drug's 100 most reported events were screened, to fit the free API quota.

## Next steps

Restricted comparator (DPP-4 and SGLT2 inhibitors), Bayesian EBGM/IC, deduplication from the quarterly ASCII files, MedDRA SMQ grouping, and a time-to-signal analysis showing when each signal would first have crossed the threshold.

## Data and licence

Data: U.S. FDA, FAERS via [openFDA](https://open.fda.gov/apis/drug/event/). openFDA notes that its data are not validated and should not be used for medical decisions. Only aggregate counts are stored here; no individual reports. Code: MIT licence.

## Author

VINOD KUMAR REDDY BANAVASI, MS Biotechnology, University of South Florida.
