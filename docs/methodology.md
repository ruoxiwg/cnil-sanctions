# Methodology

## 1. Collection

**Sanctions table.** The CNIL publishes one table per year on
[cnil.fr/fr/les-sanctions-prononcees-par-la-cnil](https://www.cnil.fr/fr/les-sanctions-prononcees-par-la-cnil)
(16 tables, 395 rows on 2 April 2026). Two layouts coexist:

- 2018 → 2026: date, type of organisation, breaches, decision
- 2011 → 2017: date, organisation, theme, breaches, decision

Both were saved in the same 5-column file (`raw/sanctions_cnil_raw.tsv`), the old "theme" column being kept in braces
at the end of the breaches. The glossary tooltips of the page (definitions that pop up on words like "minimisation")
were removed from the cells.

**Deliberations.** 132 rows link to the full deliberation on Légifrance. Légifrance does not allow automated
downloads (bot protection), so the texts were opened one by one in a browser and the extraction rules of
`src/nlp_deliberations.py` were applied to each page. The extracted fields are versioned in
`raw/deliberations_features_raw.tsv`. The same texts are also available in bulk in the DILA open data
(fund "CNIL", XML), on which `extract_features()` can be re-run.

The [data.gouv.fr sanctions dataset](https://www.data.gouv.fr/fr/datasets/sanctions-prononcees-par-la-cnil/) was
checked but only contains yearly totals, so it is used as a cross-check, not as a source.

## 2. Cleaning (`src/parse_sanctions.py`)

- **Amounts** are parsed from the decision text: "27 millions d'euros", "1 500 000 euros", "d'un million d'euros",
  "1.000 euros", and decisions with two fines ("60 et 40 millions d'euros").
- **Decision type**: liquidation of a penalty payment, fine, call to order, warning, injunction, dismissal.
- **Simplified procedure**: flagged from the mention "(procédure simplifiée)" in the organisation.
- **Organisation**: the CNIL describes the organisation instead of naming it. A first keyword at the start of
  the label gives the category (MEDECIN, COMMUNE, ASSOCIATION…), then keyword rules give the business sector.
- **Breach themes**: 16 themes matched with keywords on the breaches, accents removed.
- One typo in the source (date "20/07/201") is fixed to 2017.

## 3. Text mining (`src/nlp_deliberations.py`)

Rule-based extraction with regular expressions. The texts are long (up to 180,000 characters) but very
formatted, which makes rules reliable and easy to check:

| Field | Rule |
|---|---|
| Turnover | sentences with "chiffre d'affaires" followed by an amount; sentences about the legal ceiling ("4 % du chiffre d'affaires", "ne pouvant excéder") are skipped |
| Redacted turnover | "[…]" within the same sentence |
| GDPR articles | "article(s) 5, 6 et 32 du RGPD / du règlement" |
| Fine in the text | "amende administrative d'un montant de …", otherwise the amount after "décide" |
| Context flags | "mise en demeure", "récidive", "données de santé / sensibles", "mineurs / enfants" |

Quality checks:

- 42 turnovers were found, 5 of them lower than 10 times the fine were discarded (the regex had picked the fine
  or a ceiling). 37 remain.
- When both exist, the fine read in the text matches the table in 41 cases out of 51. The 10 differences are
  decisions against several entities (Google LLC and Google Ireland, for example) where the text gives the amounts
  separately, or texts where the first amount found is not the final one. **The cnil.fr table is therefore the
  reference**; the text is only used for the 15 older fines that have no amount in the table. These 15 amounts were checked by
  hand against the operative part of each deliberation, and 3 of them were corrected in the raw file.

## 4. Analysis and model

- **Scope of the model**: fines decided under the GDPR (from 25 May 2018), 256 decisions. Older fines were capped
  at €150k then €3M, so they follow a different logic.
- **Target**: log10 of the amount. Amounts go from €500 to €325M.
- **OLS** with robust standard errors (HC3) to explain the effect of each factor. A coefficient is read as a
  multiplier: 10^coef.
- **Random forest** and gradient boosting to check how much a non-linear model gains (repeated 5-fold cross-validation).
- **Size effect**: on the 29 ordinary-procedure fines with a known turnover, regression of log(fine) on
  log(turnover), which gives an elasticity.

## 5. Appeals before the Conseil d'Etat (`src/appeals.py`)

- A sanction of the CNIL can be challenged before the Conseil d'Etat within two months. The court can uphold it,
  annul it or lower the fine.
- Search on Légifrance (case law of the Conseil d'Etat) with the queries `"formation restreinte" "informatique et
  des libertés"`, `"sanction pécuniaire" "informatique et des libertés"` and `CNIL "formation restreinte" sanction`.
  93 decisions came out. Most are not about a sanction (complaints closed by the CNIL, formal notices, intelligence
  files) and were left out.
- 39 decisions rule on 41 sanctions we have in the table. Each one was linked by hand to its CNIL decision with the
  date and the reference of the deliberation (SAN-...), then the outcome was read in the operative part ("Article
  1er"). One decision covers three sanctions (GERS, Santestat, Cegedim Santé); a QPC and a first referral to the
  CJEU were not counted as a ruling. Lexeek (2011) is left out because its sanction is not in the cnil.fr table.
- Outcomes: Upheld (application rejected), Reduced (amount lowered), Annulled, Pending (Groupe Canal+, question sent
  to the CJEU). Two upheld decisions only changed how long the sanction stays online.

## 6. Limits

- 256 fines is a small sample, and 29 for the size effect.
- The turnover is redacted in about 60 % of the GDPR-era deliberations.
- The CNIL weighs criteria that are not in the published table (duration, number of people affected, cooperation
  during the procedure). The model explains about two thirds of the variance, not more.
- Appeals that are not judged yet are not published, so recent sanctions (2024-2025) look less appealed than
  they will be.
- Keyword rules can misclassify an organisation or a breach. They are kept simple so that every result can be traced
  back to the source row.
