# Part 2. What FAERS is, and why it is tricky

## 2.1 Pharmacovigilance in one paragraph

Clinical trials enrol a few thousand people for a limited time. Rare side effects, or side effects in groups that trials leave out, only show up once millions of people use a drug. **Pharmacovigilance** is the work of watching for those problems after approval. One of its main tools is a **spontaneous reporting system**: a database where anyone can send in a report saying "this person took this drug and this happened".

## 2.2 FAERS

The **FDA Adverse Event Reporting System (FAERS)** is the US version. Reports come from:

* drug companies (they are legally required to forward reports they receive),
* health professionals,
* patients, family members and lawyers.

Each report lists one or more drugs (with a role: primary suspect, secondary suspect, concomitant, interacting) and one or more reactions. Reactions are coded in **MedDRA**, a standard medical dictionary. This project uses MedDRA **Preferred Terms (PTs)**, for example "PANCREATITIS" or "IMPAIRED GASTRIC EMPTYING".

The FDA publishes FAERS as quarterly files. **openFDA** serves the same data through a free web API, which is what this project uses. We only download **counts**, never individual reports.

## 2.3 The single most important sentence

> **A FAERS report says that someone suspected a link. It does not show that the drug caused the event.**

Everything in this project produces *hypotheses* for further study, not conclusions.

## 2.4 Why FAERS numbers are biased (and how this project responds)

| Problem | What it means | What this repo does about it |
|---|---|---|
| **No denominator** | We do not know how many people took the drug, so we cannot compute a rate or a risk | Use disproportionality (Part 3), which compares drugs with each other inside the database instead |
| **Under-reporting** | Most adverse events are never reported. The share reported differs by drug, event and year | Stated as a limitation. Nothing can fix it inside FAERS |
| **Stimulated (notoriety) reporting** | News stories, safety warnings and lawsuits make people report a specific event much more. GLP-1 drugs had huge media coverage and active litigation on gastroparesis | Figure 3 shows the reporting surge over time. Figure 4 repeats the analysis using only reports from health professionals |
| **Weber effect** | Reports for a new drug tend to rise for about two years after launch, then fall, regardless of true risk | Tirzepatide (launched 2022) is still in its early reporting years, so its numbers are not directly comparable with exenatide (2005) |
| **Confounding by indication** | People on diabetes drugs already have more diabetes problems (for example diabetic gastroparesis, hypoglycaemia with insulin) | Figure 7 repeats the analysis against DPP-4 and SGLT2 inhibitors only |
| **Duplicates** | The same case can arrive from the company, the doctor and the patient | Follow-up versions of one case are meant to be collapsed, but the same patient reported separately by different sources can still appear twice. Main counts are not deduplicated; for the five headline pairs a deduplicated recount is done (Parts 6 and 7) |
| **Drug role** | A drug can be listed as a suspect or as just "also taking". openFDA's search cannot require that the GLP-1 drug and the suspect role sit on the same drug entry | We count any mention. For the headline pairs a suspect-only recount is done (Part 7) |
| **Product and dosing errors** | Pen misuse, wrong dose, and compounded semaglutide during the 2022 to 2025 shortage generate many reports | They show up in the untargeted screen (Figure 5). They are real reporting patterns but they are not pharmacology |
| **Name matching** | openFDA's "harmonised" drug fields did not cover tirzepatide or dulaglutide when this was built | We match on the FAERS active substance field instead, which covered all five drugs |

Next: [Part 3. The statistics, step by step](03_statistics.md)
