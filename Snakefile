# Snakemake pipeline: public FAERS counts -> PRR/ROR signals -> figures.
# Run everything with:   snakemake -c1
# See the plan without running:  snakemake -n
configfile: "config/config.yaml"

rule all:
    input:
        "data/processed/targeted_counts.csv",

rule fetch_counts:
    """Download report counts from openFDA (cached in data/raw/cache)."""
    output:
        targeted="data/processed/targeted_counts.csv",
        screen="data/processed/screen_counts.csv",
        quarterly="data/processed/quarterly_reports.csv",
        meta="data/processed/fetch_metadata.json",
    script:
        "workflow/scripts/fetch_counts.py"
