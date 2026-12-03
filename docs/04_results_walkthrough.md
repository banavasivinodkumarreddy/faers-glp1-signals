# Part 4. Reading the results

Numbers below come from `results/tables/` for reports received 1 Jan 2015 to 30 Jun 2026 (openFDA data last refreshed 28 Oct 2026). There are 15,710,824 reports in that window; 7,605,871 came from health professionals.

| Drug | Reports mentioning it | Of those, from health professionals |
|---|---|---|
| Tirzepatide | 160,954 | 13,034 (8%) |
| Semaglutide | 100,910 | 32,055 (32%) |
| Dulaglutide | 88,293 | 14,264 (16%) |
| Liraglutide | 34,718 | 12,600 (36%) |
| Exenatide | 32,773 | 5,588 (17%) |

Already this table is a lesson. Tirzepatide has been on the market for four years and has the most reports, and over 90% of them are not from health professionals. That says more about **who reports and how** than about how safe the drug is.

## 4.1 Positive controls behave as expected

Nausea, vomiting and constipation are known, labelled effects. If the method did not flag them, something would be wrong. All five drugs show an ROR above 1 for nausea and vomiting (Figure 1, Figure 2). Exenatide has the weakest GI signals. One possible reason is that it is the oldest drug, so its well known effects are less likely to be reported again (the Weber effect in reverse). That is a guess, not something this data can test.

## 4.2 Pancreas and gallbladder

Pancreatitis is disproportionately reported for every drug (ROR 4.4 for tirzepatide up to 19.7 for liraglutide, all reports). Gallstones and gallbladder inflammation also signal for most drugs. Both are already in the labels. Rapid weight loss itself raises gallstone risk, so FAERS cannot separate a drug effect from a weight-loss effect.

## 4.3 Gut motility, and why stimulated reporting matters

"Impaired gastric emptying" gives the biggest numbers in the whole project: ROR 93 for semaglutide (3,876 reports). But look at Figure 6: almost none of those reports exist before 2023, and then they arrive in sudden bursts. Only 320 of the 3,876 came from health professionals. When we keep only those, the semaglutide ROR drops from 93 to 31 (Figure 4).

That pattern (late, bursty, mostly non-clinician) is the fingerprint of **stimulated reporting**. Gastroparesis litigation in the US began in 2023. The signal is still above 1 among clinicians, and slowed gastric emptying is how the drug works, so there is plausibility. But the size of the raw ROR should not be quoted as if it measured risk.

## 4.4 Optic ischaemic neuropathy (NAION)

Semaglutide shows ROR 93 (872 reports), and it stays very high (106) when only health-professional reports are kept. Figure 6 shows reports start in mid 2024, right after the first published observational study on this question. So this signal is real **as a reporting pattern** and it holds among clinicians, but its timing shows it was triggered by publicity. FAERS alone cannot tell us whether the true risk is raised. This is exactly the kind of signal that justifies a proper epidemiological study, which is what regulators did.

## 4.5 Suicidal ideation

Mixed and fragile. With all reports, semaglutide is just above 1 (ROR 2.1), tirzepatide below 1 (0.79), and dulaglutide and exenatide well below 1. With only health-professional reports, semaglutide (3.7), tirzepatide (2.8) and liraglutide (1.8) move above 1. The direction flipped for tirzepatide depending on who reported. When a result changes sign under a reasonable sensitivity analysis, the honest conclusion is "inconclusive in FAERS". Confounding is also likely: obesity and diabetes are themselves linked to depression.

## 4.6 Thyroid cancer, alopecia, aspiration

* **Thyroid cancer**: modest RORs (1.0 to 3.9). Thyroid scans and checks are more common in people told about a boxed warning, so more cancers may be found and reported (detection bias). Note this uses the broad PT "Thyroid cancer", not medullary thyroid cancer specifically.
* **Alopecia**: only tirzepatide signals (ROR 1.6), and weakly. Fits with hair loss after rapid weight loss of any cause.
* **Aspiration**: semaglutide only (ROR 2.2, 99 reports). Small numbers, plausible mechanism (food left in the stomach), consistent with anaesthesia guidance.

## 4.7 The untargeted screen (Figure 5)

When you let the data choose, the strongest signals are often **not side effects at all**:

* "Weight loss poor", "Therapeutic response changed" are about **effectiveness** expectations.
* "Incorrect dose administered", "Extra dose administered", "Accidental underdose", "Intercepted product selection error" are **medication errors**. Tirzepatide's list is dominated by them.
* "Injection site nodule", "Device leakage" for exenatide reflect its **delivery device**.
* "Glycosylated haemoglobin increased", "Diabetic ketoacidosis" for liraglutide and dulaglutide reflect the **disease being treated** (confounding by indication).

This is the most useful lesson for an interview: an automated screen surfaces every kind of reporting pattern, and a human with domain knowledge has to sort pharmacology from noise.

## 4.8 Against other diabetes drugs (Figure 7)

Swapping "all other drugs" for DPP-4 and SGLT2 inhibitors (204,324 comparator reports with no GLP-1 drug) changes the picture in instructive ways:

* **Hypoglycaemia flips.** Against all drugs, every GLP-1 drug looked over-reported (ROR 2.5 to 5.5). Against diabetes drugs, every one is **under** 1 (0.36 to 0.81). The original signal was the disease and its treatment, not the GLP-1 drug. This is the cleanest example of confounding by indication in the project.
* **Pancreatitis shrinks a lot.** Semaglutide drops from 9.1 to 1.8, dulaglutide from 9.4 to 1.9, and tirzepatide from 4.4 to 0.88 (no longer a signal). Liraglutide stays highest at 3.9. Diabetes and obesity themselves raise pancreatitis risk.
* **Gut motility and NAION hold.** Impaired gastric emptying stays very high (semaglutide 76, dulaglutide 41), and so does optic ischaemic neuropathy for semaglutide (105). These do not look like diabetes artefacts.
* **Suicidal ideation and thyroid cancer go up.** Semaglutide suicidal ideation rises from 2.1 to 4.5. But DPP-4 and SGLT2 users are older people with type 2 diabetes, while semaglutide and tirzepatide are also used for weight loss in younger people. So for these two drugs the comparator is not well matched, and this rise should not be over-read.

## 4.9 Time to signal (Figure 8)

Rebuilding the table quarter by quarter asks "when would routine monitoring have noticed?".

* **Impaired gastric emptying with semaglutide was a stable signal from 2018 Q3, with just 4 reports.** It stayed on every quarter after that. Litigation began in 2023. So publicity made the signal much **bigger** (ROR around 11 in 2022, over 40 by late 2024), but it did not **create** it. This is the most useful nuance in the project.
* **NAION with semaglutide flickered.** It first crossed the threshold in 2021 Q1 with 3 reports, switched off and on through 2023, and only became stable in 2024 Q1 with 9 reports, just before the first published study. Then reports jumped from 13 to 100 within two quarters.
* **Semaglutide and tirzepatide signals appear before approval** (2016 and 2018). Those are reports from clinical trials, which companies must send to FDA. Nausea showing up during trials is expected.
* **Exenatide and liraglutide show 2015 for most events** only because the data window starts then; those signals were already known.

Limitations: the rule (3 reports, lower CI above 1) is lenient on purpose, so "first flagged" often means "first hint". Quarter of receipt is not the quarter the event happened.

## 4.10 Bayesian check

The IC025 rule and the ROR rule agree on all 85 targeted pairs (67 signals, 18 not). With counts this large, shrinkage changes little. It would matter for rarer events or the first year of a new drug.

## 4.11 What I would not say

* "Semaglutide causes blindness." FAERS cannot show causation.
* "Tirzepatide is safer than semaglutide." Different launch dates, different reporters, different products.
* "The risk is 93 times higher." ROR is a reporting ratio, not a risk ratio.

Next: [Part 5. Interview questions](05_interview_qa.md)
