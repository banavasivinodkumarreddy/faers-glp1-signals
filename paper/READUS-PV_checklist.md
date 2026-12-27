# READUS-PV checklist for this study

READUS-PV is the reporting guideline for disproportionality analyses (Fusaroli M, et al. *Drug Safety* 2024;47(6):575-584, doi:10.1007/s40264-024-01421-9). It has 14 items with 32 recommendations for the main text and 4 items for the abstract. The wording below paraphrases each item; check the published table before submission.

| Item | What must be reported | Where in this study |
|---|---|---|
| 1a | Identify as a disproportionality analysis; name data type and database | Title |
| 1b | Name the drugs and events studied | Title |
| 2a | Drugs, their use, the events and existing knowledge | Introduction, paragraph 1 |
| 2b | Rationale for the analysis | Introduction, paragraph 2 |
| 2c | Why ICSR data and disproportionality suit the question | Introduction, paragraph 2 |
| 3 | Objectives naming events, drugs and reference group | Introduction, last paragraph |
| 4a | Study design: disproportionality analysis of ICSRs | Methods, Design |
| 4b | Primary and sensitivity analyses, case-by-case review | Methods, Design; Methods, Confirmatory analyses (protocol in `paper/protocol.md`); Methods, Additional sensitivity analyses (post hoc, labelled as such) |
| 5a | Database, custodian, coverage, coding dictionaries | Methods, Data source; Canada Vigilance in Methods, Confirmatory analyses (iv); FDA quarterly FAERS ASCII files in Methods, Additional sensitivity analyses (viii) |
| 5b | Extraction date, pre-processing, exclusions | Methods, Data source; `data/processed/fetch_metadata.json`; case-level deduplication counts in `data/processed/faers_ascii_dedup_meta.json` |
| 6a | Study population and restrictions | Methods, Data source |
| 6b | Key variables | Methods, Variables |
| 6c | Drug and event grouping, ingredient vs brand, drug role | Methods, Variables (active ingredient incl. salts; any role in counts, suspect role checked in cases); grouped Preferred Terms in Methods (v), groups listed in `config/config.yaml` |
| 6d | Other data sources and how they link | Methods, External data (Wikipedia, PubMed, Medicare Part D), linked by month or year |
| 7a | Descriptive statistics and tests | Methods, Statistics |
| 7b | Disproportionality measures, thresholds and why | Methods, Statistics (ROR, PRR, IC025); EBGM in Methods (vi); false discovery rate in Methods (ix) |
| 7c | Sensitivity analyses and confounding control | Methods, Statistics (clinician-only, diabetes-drug comparator, within-class); negative controls, ITS, deduplicated suspect-only numerator; weight-loss-drug comparator (vii); reporting delay (x) |
| 7d | Case-by-case methods, causality algorithm | Methods, Case review (no formal causality algorithm; Bradford Hill scorecard) |
| 7e | Methods for other data sources | Methods, Attention and exposure |
| 8a | Number of reports at each stage, exclusions | Results, paragraph 1; Table 1 |
| 8b | Demographic and clinical characteristics | Results, Table 2 |
| 9 | All disproportionality results with CIs, plus sensitivity | Results; Tables 3 and 4; Figure 5; `results/tables/` |
| 10 | Case-by-case findings | Results, Table 2 |
| 11 | Discussion against objectives and literature; expected vs emerging | Discussion |
| 12a | Generalisability | Discussion, Limitations |
| 12b | Clinical relevance | Discussion |
| 12c | Further study designs | Discussion, last paragraph |
| 13 | General and specific limitations, with mitigation | Discussion, Limitations |
| 14a | Funding | Declarations |
| 14b | Conflicts of interest | Declarations |
| 14c | Ethics approval | Declarations (public, de-identified data) |
| 14d | Data, code (with versions) and protocol availability | Declarations; GitHub repository; protocol `paper/protocol.md` (commit 3c3e6c5; OSF https://osf.io/6ecg4) with deviations log |

Updated 26 December 2026 for the post hoc analyses added to the manuscript in December 2026.
