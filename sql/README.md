# SQL

Queries written for BigQuery (standard SQL).

To reproduce:

1. Create a dataset `cnil` in your own GCP project.
2. Load `data/cnil_sanctions_enriched.csv` as the table `cnil.sanctions_enriched` and `data/cnil_appeals.csv` as `cnil.appeals` (schema auto-detect, header row).
3. Run `01_sanctions.sql` once to create the clean view, then the other files in any order.

| File | Output |
|---|---|
| `01_sanctions.sql` | view `cnil.sanctions`: typed columns, booleans, only what the analysis uses |
| `02_fines_by_year.sql` | decisions, fines and amounts per year, share of simplified procedure |
| `03_fines_by_sector.sql` | GDPR-era fines by type of organisation, share of the total amount |
| `04_breach_themes.sql` | one row per breach theme: frequency, median fine, total |
| `05_fine_vs_turnover.sql` | fines with a known turnover, compared with the GDPR ceiling |
| `06_dashboard_kpis.sql` | headline numbers of the dashboard |
| `07_appeal_rate.sql` | share of fines taken to the Conseil d'Etat, by size of fine |
| `08_appeal_outcomes.sql` | what the Conseil d'Etat decided: upheld, reduced, annulled |

The results match the notebooks (e.g. 256 GDPR-era fines, 86.5 % of the amount in the 10 largest).
