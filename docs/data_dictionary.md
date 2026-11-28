# Data dictionary

## `data/cnil_sanctions_enriched.csv`

One row per decision of the CNIL restricted committee (395 rows, June 2011 – April 2026).

### From the cnil.fr table

| Column | Description |
|---|---|
| `decision_id` | Internal id, `CNIL-0001` = most recent |
| `date`, `year` | Date of the decision |
| `regime` | `GDPR` from 25 May 2018, `Pre-GDPR` before (different fine ceilings) |
| `organisation` | Organisation as described by the CNIL (anonymised, e.g. "OPÉRATEUR DE TÉLÉPHONIE MOBILE") |
| `org_category` | Company, Public sector, Political & non-profit, Health practitioner, Legal profession, Individual |
| `sector` | Business sector for companies (keyword rules on `organisation`), otherwise = `org_category` |
| `simplified_procedure` | 1 if decided under the simplified procedure (since 2022, fines capped at €20,000) |
| `breaches` | Breaches (*manquements*) as listed by the CNIL, separated by ` \| ` when available |
| `case_context` | 2011-2017 only: theme column of the old tables (e.g. "Vidéosurveillance") |
| `decision` | Decision text (e.g. "Amende administrative de 27 millions d'euros et injonction") |
| `decision_type` | Amende, Liquidation d'astreinte, Rappel à l'ordre, Avertissement, Injonction, Non-lieu / relaxe |
| `amount_eur` | Amount in euros (sum when two fines were imposed in the same decision) |
| `n_fines` | Number of fines in the decision (2 for Google LLC + Google Ireland in 2020, for example) |
| `with_injunction` | 1 if an injunction (order to comply) comes with the decision |
| `publicity` | Pre-2018 decisions only: public or not public |
| `legifrance_id`, `legifrance_url` | Link to the full deliberation when the CNIL gives one (132 deliberations) |
| `th_*` | 16 breach themes (1 = cited): cookies, security, breach notification, prospecting, video, data subject rights, cooperation, retention, minimisation, information, lawfulness & consent, DPO, DPIA, processor, sensitive data, records |
| `n_breach_themes` | Number of themes cited |

### From the full text of the deliberations (`src/nlp_deliberations.py`)

Empty when the decision has no published deliberation (most simplified-procedure decisions).

| Column | Description |
|---|---|
| `san_number` | Number of the deliberation (e.g. SAN-2025-004) |
| `turnover_eur`, `turnover_year` | Turnover quoted by the CNIL (largest value, often the group turnover) |
| `turnover_redacted` | 1 if the turnover is redacted ("[…]") in the published text |
| `turnover_valid` | 0 when the value found is less than 10x the fine (regex picked the fine itself); the turnover is then emptied |
| `employees` | Headcount quoted in the text |
| `gdpr_articles`, `n_gdpr_articles` | GDPR articles cited ("5 6 32 83") |
| `art_XX_*` | One flag for each of the 18 most cited articles |
| `fine_in_text_eur` | Fine read in the text. Less reliable than the table when several entities are fined: only used when the table has no amount |
| `mise_en_demeure`, `recidive`, `sensitive_data`, `minors` | 1 if the text mentions a formal notice, a repeated breach, sensitive data, minors |
| `text_length` | Length of the text in characters |

### Computed

| Column | Description |
|---|---|
| `amount_source` | `cnil.fr table` or `deliberation text` (15 pre-2019 fines had no amount in the table) |
| `fine_pct_turnover` | Fine / turnover × 100 |
| `log10_amount`, `log10_turnover` | Log10 of the amounts, used by the model |
| `is_fine` | 1 if `decision_type` = Amende |
| `model_sample` | 1 for the 256 GDPR-era fines with a known amount (sample of the regression) |

## `data/cnil_appeals.csv`

One row per sanction challenged before the Conseil d'Etat (41 rows). Built by `src/appeals.py`.

| Column | Description |
|---|---|
| `decision_id` | Key to join with `cnil_sanctions_enriched.csv` |
| `cnil_decision_date`, `cnil_year`, `cnil_ref` | Date and reference of the CNIL decision (SAN-..., SANPS-... for the simplified procedure) |
| `appellant` | Who brought the appeal, as named by the Conseil d'Etat |
| `regime`, `org_category`, `sector`, `simplified_procedure`, `decision_type` | Copied from the sanctions table |
| `initial_amount_eur` | Fine decided by the CNIL |
| `ce_date`, `ce_number` | Date and case number of the Conseil d'Etat decision |
| `outcome` | Upheld, Reduced, Annulled or Pending |
| `final_amount_eur` | Amount after the appeal (0 if annulled, empty if pending or not a fine) |
| `reduction_eur`, `reduction_pct` | Initial minus final amount, in euros and in % |
| `months_to_decision` | Months between the CNIL decision and the ruling |
| `note` | Details (publication period changed, question sent to the CJEU) |
| `ce_url` | Link to the decision on Légifrance |

## Other files

| File | Content |
|---|---|
| `raw/sanctions_cnil_raw.tsv` | The cnil.fr tables as collected: date, organisation, breaches, decision, Légifrance id |
| `raw/deliberations_features_raw.tsv` | Fields extracted from the 132 deliberations |
| `raw/conseil_etat_raw.tsv` | Conseil d'Etat decisions on CNIL sanctions, linked by hand to `decision_id` |
| `data/cnil_breach_themes_long.csv` | One row per (decision, breach theme cited), 982 rows: easier to chart themes in a BI tool |
| `data/sanctions_clean.csv` | Output of `parse_sanctions.py` |
| `data/deliberations_features.csv` | Output of `nlp_deliberations.py` |
| `data/model_coefficients.csv` | Coefficients of the OLS model (used by the dashboard estimator) |
