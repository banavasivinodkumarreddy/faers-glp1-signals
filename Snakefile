# Snakemake pipeline: public FAERS counts -> PRR/ROR signals -> figures.
# Run everything with:            snakemake -c1
# See the plan without running:   snakemake -n
configfile: "config/config.yaml"

rule all:
    input:
        "results/tables/signals_summary.csv",
        "results/figures/fig1_forest_targeted.png",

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

rule make_figures:
    """Draw the six figures used in the README."""
    input:
        targeted=rules.score_signals.output.targeted,
        screen=rules.score_signals.output.screen,
        quarterly=rules.fetch_counts.output.quarterly,
        event_trend=rules.fetch_counts.output.event_trend,
    output:
        forest="results/figures/fig1_forest_targeted.png",
        heatmap="results/figures/fig2_heatmap_ror.png",
        trend="results/figures/fig3_reports_per_quarter.png",
        sensitivity="results/figures/fig4_hcp_sensitivity.png",
        screen_fig="results/figures/fig5_untargeted_screen.png",
        event_trend="results/figures/fig6_event_trends.png",
    script:
        "workflow/scripts/make_figures.py"
