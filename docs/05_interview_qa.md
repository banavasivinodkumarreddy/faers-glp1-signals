# Part 5. Interview questions you should be ready for

Short answers in your own words. Practise saying them out loud.

**Q. Explain this project in 30 seconds.**
I used public FDA adverse event reports to check which side effects are reported more often than expected for five GLP-1 drugs, including Ozempic and Mounjaro. I built the 2x2 tables from the openFDA API, computed PRR and ROR with confidence intervals, ran a sensitivity analysis using only reports from health professionals, and showed how publicity shapes the signals. The pipeline is in Snakemake with tests, and every limitation is written down.

**Q. How do GLP-1 drugs work?**
They activate the GLP-1 receptor, a GPCR on beta cells, the stomach and the brain. That raises cAMP, boosts insulin release only when glucose is high, lowers glucagon, slows gastric emptying and reduces appetite. Natural GLP-1 lasts about two minutes because DPP-4 cuts it, so the drugs are engineered to resist DPP-4 or to bind albumin.

**Q. What is FAERS?**
The FDA's database of spontaneous adverse event reports from companies, health professionals and the public. It is used for post-marketing safety surveillance and generates hypotheses, not proof.

**Q. What is the difference between PRR and ROR?**
Both compare how often an event appears in a drug's reports versus all other reports. PRR compares proportions, ROR compares odds. For rare events they are nearly equal. ROR has a simpler confidence interval and is popular in published FAERS studies; PRR is used in the Evans rule.

**Q. Why can't you calculate risk from FAERS?**
There is no denominator. We do not know how many people took the drug or how many events went unreported.

**Q. What is the Weber effect?**
Reports for a new drug rise for about two years after launch and then decline, regardless of true risk. It makes new and old drugs hard to compare.

**Q. What is stimulated reporting? Did you see it?**
Reporting jumps after media coverage, safety alerts or lawsuits. Yes: impaired gastric emptying reports for semaglutide barely existed before 2023, then came in bursts, mostly from non-clinicians. Restricting to health-professional reports cut the ROR from 93 to 31.

**Q. What is confounding by indication?**
The disease the drug treats causes events of its own. In my untargeted screen, liraglutide and dulaglutide showed signals for raised HbA1c and diabetic ketoacidosis. That is diabetes, not the drug.

**Q. How would you improve this?**
(1) Deduplicate cases using the quarterly ASCII files. (2) Limit to primary suspect drugs. (3) Group terms with MedDRA SMQs. (4) Fit EBGM across the whole database. (5) Use an obesity-matched comparator for semaglutide and tirzepatide. (6) Check signals in a second database such as EudraVigilance or VigiBase, then in real-world data with an active comparator design.

**Q. Why did you add a diabetes-drug comparator?**
To separate the drug from the disease. Against all drugs, hypoglycaemia looked over-reported for every GLP-1 drug. Against DPP-4 and SGLT2 inhibitors it dropped below 1. Pancreatitis shrank from about 9 to under 2 for semaglutide. Gastric emptying and NAION stayed high, which makes them more interesting.

**Q. What is the information component?**
The WHO's Bayesian disproportionality measure. It compares observed with expected reports on a log2 scale and adds 0.5 to both, which shrinks estimates from small counts toward zero. Signal if the lower 95% bound, IC025, is above 0.

**Q. What is new in your project compared with published FAERS GLP-1 papers?**
The time-to-signal analysis. I rebuilt the table quarter by quarter to see when each signal would first have been flagged and when it became stable. The semaglutide gastric emptying signal was already stable in 2018 with four reports, five years before the lawsuits. Publicity made it bigger, but did not create it. The NAION signal flickered on and off from 2021 and only became stable in early 2024.

**Q. What is your main research finding?**
Time-resolved analysis separates signals that public attention amplified from ones it created. Semaglutide and gastric emptying was a stable signal from 2018, years before the 2024 surge, so attention inflated it about fourfold but did not create it. Tirzepatide and NAION, and semaglutide and suicidal ideation, only appeared with the surge.

**Q. How did you measure attention?**
Monthly Wikipedia pageviews and PubMed publication counts, linked to monthly FAERS counts. I differenced the log series to remove trends, then used cross-correlation and Granger tests in both directions, with a Bonferroni correction.

**Q. How did you get a denominator for FAERS?**
Medicare Part D claims per drug per year. Semaglutide's overall reports per claim fell while gastric-emptying reports per claim rose 8.6-fold. Caveat: Medicare is mostly over 65 and excludes weight-loss-only prescriptions.

**Q. What is a Weibull shape parameter telling you?**
How the hazard changes after starting a drug. Below 1, events cluster early; above 1, risk builds over time. Semaglutide NAION flipped from below 1 to above 1 once same-day onsets (possible data artefacts) were removed, which is why I always run that sensitivity check.

**Q. What is signal validation?**
The step after detection: checking case quality, drug role, duplicates, alternative explanations, time to onset, consistency across comparators and plausibility, before deciding whether a signal needs formal study. My scorecard maps each check to a Bradford Hill viewpoint.

**Q. Your Evans rule flagged dozens of pairs. Isn't that a multiple-testing problem?**
Yes. Disproportionality is a screening tool, so it tolerates false positives on purpose, and every signal still needs clinical review. I did not correct p-values, and I say so in the README.

**Q. How does this connect to QC / GMP or medical affairs work?**
The same thinking applies: know where the data come from, document every step so it can be reproduced, separate a signal from a conclusion, and communicate uncertainty clearly without overstating it. Medical affairs teams answer exactly these questions when clinicians ask about a safety headline.

**Q. Did you use AI?**
Answer honestly about how you built it and what you checked yourself. Make sure you can rebuild any 2x2 table by hand from the CSV.
