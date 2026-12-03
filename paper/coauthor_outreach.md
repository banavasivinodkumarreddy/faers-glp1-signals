# Finding a faculty co-author, and registering the protocol

Nothing here has been sent or registered. These are steps for VINOD to do himself.

## Why a co-author

A pharmacovigilance journal will take a student-led disproportionality study far more seriously with a faculty pharmacoepidemiologist, clinical pharmacist or ophthalmologist on it. They also catch clinical mistakes that data work misses (for example how NAION is diagnosed and coded).

## Who to ask (in this order)

1. A pharmacoepidemiology or pharmacy outcomes faculty member at USF (Taneja College of Pharmacy, or the College of Public Health epidemiology group). Look for people who have published on FAERS, VigiBase or drug safety.
2. A USF Health ophthalmologist with an interest in neuro-ophthalmology, for the NAION part.
3. Your own lab PIs, as a route to an introduction rather than as co-authors, unless they want to be involved.

Check each person's recent papers on PubMed first and mention one in your email.

## Email template

> **Subject:** Student pharmacovigilance study on GLP-1 drugs, looking for a faculty co-author
>
> Dear Dr [Name],
>
> I am an MS Biotechnology student at USF Morsani. I read your paper on [specific paper] and it shaped how I approached a project I would value your view on.
>
> Using only public data, I studied how media and scientific attention changed FDA adverse event reporting for GLP-1 drugs (semaglutide, tirzepatide). The study combines disproportionality analysis of 15.7 million FAERS reports with change-point and interrupted time series models, Wikipedia and PubMed attention measures, Medicare Part D exposure, review of 7,375 case reports, negative-control events and replication in Canada Vigilance. The confirmatory analyses followed a protocol committed before they were run and registered on OSF (https://osf.io/6ecg4).
>
> The main finding is that semaglutide with impaired gastric emptying was a stable signal years before the 2023 to 2024 media attention, while tirzepatide with NAION had no signal until attention arrived.
>
> The code, results and a draft research letter following the READUS-PV guideline are here: https://github.com/banavasivinodkumarreddy/faers-glp1-signals
>
> Would you be open to a 20 minute conversation about whether this could become a short paper, and whether you would consider joining as a co-author and supervising the clinical interpretation?
>
> Thank you for your time,
> Vinod Kumar Reddy Banavasi
> MS Biotechnology, USF Morsani College of Medicine
> ORCID https://orcid.org/0009-0007-0899-8927

Keep it short. If there is no reply after 10 days, send one polite follow-up, then move to the next person.

## Registering the protocol on OSF (about 15 minutes)

The protocol is already time-stamped by its Git commit (3c3e6c5, 3 December 2026), made before the confirmatory analyses ran. An OSF registration adds an independent, citable record.

1. Sign in at osf.io and create a project named "GLP-1 receptor agonist safety signals and public attention in FAERS".
2. Under Registrations, choose **New registration** and the **OSF Preregistration** template.
3. Paste the sections of `paper/protocol.md` into the matching fields (hypotheses, design, analysis plan, decision rules).
4. Be honest in the "existing data" question: choose the option saying the data existed and earlier exploratory analyses were done, and say the four confirmatory analyses were specified in a Git commit before they were run, with the commit link https://github.com/banavasivinodkumarreddy/faers-glp1-signals/commit/3c3e6c5.
5. Attach `paper/protocol.md` and submit. Registration is public once approved (you can embargo it).
6. Add the OSF DOI to the manuscript's Declarations and to the README.

Because the analyses ran the same day, call this a "time-stamped analysis plan" in the paper, not a prospective pre-registration.
