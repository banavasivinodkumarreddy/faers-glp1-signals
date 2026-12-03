# Snakemake pipeline: public FAERS counts -> PRR/ROR signals -> figures.
# Run everything with:            snakemake -c1
# See the plan without running:   snakemake -n
configfile: "config/config.yaml"

rule all:
    input:
        "results/tables/signals_summary.csv",
        "results/figures/fig1_forest_targeted.png",
        "results/tables/time_to_signal.csv",
        "results/tables/case_review.csv",
        "results/tables/lead_lag.csv",
        "results/tables/evidence_scorecard.csv",
        "results/figures/fig13_evidence_scorecard.png",

rule fetch_counts:
    """Download report counts from openFDA (cached in data/raw/cache)."""
    output:
        targeted="data/processed/targeted_counts.csv",
        screen="data/processed/screen_counts.csv",
        quarterly="data/processed/quarterly_reports.csv",
        event_trend="data/processed/event_trend_quarterly.csv",
        meta="data/processed/fetch_metadata.json",
    script:
        "workflow/scripts/fetch_counts.py"

rule fetch_extra:
    """Counts for the diabetes-drug comparator and the time-to-signal analysis."""
    output:
        comparator="data/processed/comparator_counts.csv",
        timeseries="data/processed/quarterly_pair_counts.csv",
    script:
        "workflow/scripts/fetch_extra.py"

rule fetch_cases:
    """Individual reports behind the headline signals (compact extract only)."""
    output:
        cases="data/processed/case_extract.csv",
    script:
        "workflow/scripts/fetch_cases.py"

rule fetch_attention:
    """Wikipedia pageviews, PubMed counts and Medicare Part D claims."""
    output:
        wikipedia="data/processed/wikipedia_pageviews_monthly.csv",
        pubmed="data/processed/pubmed_records_monthly.csv",
        cms="data/processed/medicare_partd_claims.csv",
    script:
        "workflow/scripts/fetch_attention.py"

rule score_signals:
    """Compute PRR, ROR, 95% CIs and signal flags."""
    input:
        targeted=rules.fetch_counts.output.targeted,
        screen=rules.fetch_counts.output.screen,
    output:
        targeted="results/tables/targeted_signals.csv",
        screen="results/tables/screen_signals.csv",
        summary="results/tables/signals_summary.csv",
    script:
        "workflow/scripts/score_signals.py"

rule score_extra:
    """Diabetes-drug comparator ROR and cumulative time to signal."""
    input:
        targeted=rules.score_signals.output.targeted,
        comparator=rules.fetch_extra.output.comparator,
        timeseries=rules.fetch_extra.output.timeseries,
    output:
        comparator="results/tables/comparator_signals.csv",
        tts="results/tables/time_to_signal.csv",
        curves="results/tables/cumulative_ror_by_quarter.csv",
    script:
        "workflow/scripts/score_extra.py"

rule score_validation:
    """Case review, time to onset, within-class ROR and change points."""
    input:
        cases=rules.fetch_cases.output.cases,
        targeted=rules.score_signals.output.targeted,
        timeseries=rules.fetch_extra.output.timeseries,
        curves=rules.score_extra.output.curves,
    output:
        review="results/tables/case_review.csv",
        tto="results/tables/time_to_onset_days.csv",
        intraclass="results/tables/intraclass_signals.csv",
        changepoints="results/tables/change_points.csv",
    script:
        "workflow/scripts/score_validation.py"

rule score_attention:
    """Lead-lag between attention and reports; exposure-adjusted reporting."""
    input:
        wikipedia=rules.fetch_attention.output.wikipedia,
        pubmed=rules.fetch_attention.output.pubmed,
        cms=rules.fetch_attention.output.cms,
        quarterly=rules.fetch_counts.output.quarterly,
        timeseries=rules.fetch_extra.output.timeseries,
    output:
        monthly="results/tables/attention_monthly.csv",
        leadlag="results/tables/lead_lag.csv",
        exposure="results/tables/exposure_rates.csv",
    script:
        "workflow/scripts/score_attention.py"

rule score_synthesis:
    """Bradford Hill style evidence scorecard for each headline signal."""
    input:
        targeted=rules.score_signals.output.targeted,
        comparator=rules.score_extra.output.comparator,
        tts=rules.score_extra.output.tts,
        intraclass=rules.score_validation.output.intraclass,
        review=rules.score_validation.output.review,
        changepoints=rules.score_validation.output.changepoints,
        leadlag=rules.score_attention.output.leadlag,
    output:
        scorecard="results/tables/evidence_scorecard.csv",
        summary="results/tables/evidence_scorecard_summary.csv",
    script:
        "workflow/scripts/score_synthesis.py"

rule make_figures_validation:
    """Figures 9 to 13: validation, attention, exposure and the scorecard."""
    input:
        tto=rules.score_validation.output.tto,
        review=rules.score_validation.output.review,
        intraclass=rules.score_validation.output.intraclass,
        changepoints=rules.score_validation.output.changepoints,
        monthly=rules.score_attention.output.monthly,
        exposure=rules.score_attention.output.exposure,
        scorecard=rules.score_synthesis.output.scorecard,
    output:
        tto_fig="results/figures/fig9_time_to_onset.png",
        intraclass_fig="results/figures/fig10_within_class.png",
        attention_fig="results/figures/fig11_attention_vs_reports.png",
        exposure_fig="results/figures/fig12_exposure_adjusted.png",
        scorecard_fig="results/figures/fig13_evidence_scorecard.png",
    script:
        "workflow/scripts/make_figures_validation.py"

rule make_figures:
    """Draw the eight figures used in the README."""
    input:
        targeted=rules.score_signals.output.targeted,
        screen=rules.score_signals.output.screen,
        quarterly=rules.fetch_counts.output.quarterly,
        event_trend=rules.fetch_counts.output.event_trend,
        comparator=rules.score_extra.output.comparator,
        tts=rules.score_extra.output.tts,
        curves=rules.score_extra.output.curves,
    output:
        forest="results/figures/fig1_forest_targeted.png",
        heatmap="results/figures/fig2_heatmap_ror.png",
        trend="results/figures/fig3_reports_per_quarter.png",
        sensitivity="results/figures/fig4_hcp_sensitivity.png",
        screen_fig="results/figures/fig5_untargeted_screen.png",
        event_trend="results/figures/fig6_event_trends.png",
        comparator_fig="results/figures/fig7_comparator.png",
        tts_fig="results/figures/fig8_time_to_signal.png",
    script:
        "workflow/scripts/make_figures.py"
