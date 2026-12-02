# Carbon Emissions Coverage in Corporate Benchmarks: The Role of Scope 3 Data Availability

This directory accompanies the article. Its unit of observation is an issuer–fiscal year in the global benchmark and an annual filing in the Chinese documentary case.

## Reproduce the published outputs

Use Python 3.12. From this directory, run:

```bash
python -m pip install -r requirements.txt
python verify_public.py
python render_figures.py
```

The first script checks the reported counts against the public registers. The second recreates Figures 1–3 under `generated/`. The formatted values of Tables 1–3 and S1–S2 are in `data/table_*.csv`. The equations are recorded in `Method_equations.tex`.

## Global benchmark

The LSEG Workspace snapshot was retrieved on 6 November 2026. The issuer-level extracts require a separate LSEG licence. With access to the same snapshot, place `reported_emissions.parquet` and `environment_energy_metrics.parquet` in `licensed_inputs/`, then run `python reproduce_licensed.py`. The scripts document the field names, identity rules, eligibility checks, scope screening, weighting, partitioning, simulation and stratified draw. Private intermediate files are written to `results/`. A later vendor vintage can change the benchmark.

The public counts, coverage estimates, decomposition, sensitivity checks and simulated reference range are in `data/`. In the coverage files, `n` counts issuers with both operational scopes, `complete` counts those with a numerical Scope 3 field, `issuer_share` is the fraction of issuers retained, and `mass_share` is the fraction of their operational emissions retained. The main geographic comparison concerns FY2024.

## Source audit and Chinese annual reports

* `issuer_audit.csv` records all 120 audit dispositions. Amounts in the register are transcribed from cited issuer publications in their printed units. The archive check is a categorical comparison. A candidate URL can lead to a document that failed the entity, period or perimeter check. Read the disposition before using an amount.
* `source_files.csv` indexes 640 public-document search records. The hash-object column distinguishes hashes of retrieved PDFs from hashes of extracted text. `public_vintages.csv` pairs ten same-period comparisons across publications.
* `china_filings.csv` records the 480 filing URLs, PDF hashes and coding outcomes. The filing frame draws on [Chen (2026), Mendeley Data, version 1](https://doi.org/10.17632/c287n97rz5.1). Original documents are hosted by CNINFO. The case comprises 66 reports with both `treated=1` (roster-linked issuer) and `post=1` (implementation period). Seven contain a documented physical allowance quantity. A zero means that a qualifying quantity was not established in this review. Page references use one-based PDF numbering.
* `search_filings.py` retrieves the public PDFs, verifies their SHA-256 hashes and locates candidate passages. It requires network access and local storage. `data/all_page_review.csv` records page interpretations. Text searches provide candidates; interpretation of quantities and their boundaries requires reading the source pages. The study has no independent second coding pass.
