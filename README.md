# What does breaking the GDPR really cost?

An analysis of the 395 sanctions published by the CNIL, the French data protection authority, between 2011 and 2026: who gets fined, for what, how much, and what happens when the fine is taken to court.

**[See the dashboard on Tableau Public](https://public.tableau.com/app/profile/ruoxi.wang6272/viz/CNILSanctions/Cover)**

![Total fines per year](images/02_total_fines_per_year.png)

## The question

The GDPR allows fines of up to €20M or 4 % of worldwide turnover. These ceilings make the headlines, but they say little about what a company actually risks. I wanted to answer three things from the CNIL's own decisions:

1. How much is a typical fine, and who pays the most?
2. Which factors push a fine up or down (sector, type of breach, size, procedure)?
3. Do fines hold when they are challenged before the Conseil d'État?

## Main findings

- **The money is concentrated.** Ten fines make up 87 % of the €1.2bn fined since the GDPR came into force, almost all of them against tech platforms and most of them about cookies. The median fine is around €15k.
- **The procedure matters more than anything else.** Since 2022 most cases go through a simplified procedure capped at €20,000. All else equal, those fines are about 50 times smaller.
- **Sector and breach count too.** Tech and telecom companies pay about 3 times more, and a cookie breach doubles the fine.
- **Size counts, but less than proportionally.** When the turnover is multiplied by 10, the fine is multiplied by about 4 (elasticity 0.62). The median fine is 0.42 % of turnover, far from the 4 % cap, and no fine goes above it.
- **Big fines get appealed, and they hold.** Almost half of the fines of €10M or more were taken to the Conseil d'État, against 6 % of those under €100k. Of the 40 appeals already judged, 35 were rejected, 4 fines were reduced and 1 sanction was annulled.

## Data

| Source | What I took |
|---|---|
| [cnil.fr, table of sanctions](https://www.cnil.fr/fr/les-sanctions-prononcees-par-la-cnil) | Date, type of organisation, breaches, decision and amount for every sanction since 2011 |
| [Légifrance, CNIL deliberations](https://www.legifrance.gouv.fr/) | Full text of 132 deliberations, used to extract turnover, staff, GDPR articles and aggravating factors |
| [Légifrance, Conseil d'État case law](https://www.legifrance.gouv.fr/) | 39 decisions ruling on 41 of the sanctions, with the outcome of the appeal |

The CNIL anonymises the organisations in its table, so the analysis works on the description of the activity, not on company names.

## Method

1. **Collection.** The cnil.fr tables and the Légifrance pages were collected and checked row by row against the source.
2. **Cleaning** (`src/parse_sanctions.py`). Dates, amounts written in words ("d'un million"), type of organisation, sector and 16 breach themes, all with simple keyword rules.
3. **Text mining** (`src/nlp_deliberations.py`). Regular expressions on the deliberations to find the turnover (redacted in about 60 % of them), the number of employees and the articles cited.
4. **Appeals** (`src/appeals.py`). Each Conseil d'État decision is linked to its CNIL sanction by date, reference and amount.
5. **Analysis and model** (`notebooks/`). Exploratory analysis, then a linear regression on the log of the fine with robust standard errors (R² 0.66), checked against a random forest in cross-validation (R² 0.69).
6. **SQL** (`sql/`). The figures of the dashboard rewritten as BigQuery queries.
7. **Dashboard** on Tableau Public.

More detail in [docs/methodology.md](docs/methodology.md) and [docs/data_dictionary.md](docs/data_dictionary.md).

## Repository

```
raw/          data as collected (cnil.fr table, deliberation fields, Conseil d'État decisions)
src/          cleaning, text mining and dataset scripts
data/         clean datasets used by the notebooks, the SQL and the dashboard
notebooks/    01 exploratory analysis, 02 model
sql/          BigQuery queries (see sql/README.md)
images/       charts from the notebooks
docs/         methodology and data dictionary
```

## Reproduce

```bash
pip install -r requirements.txt
cd src
python parse_sanctions.py
python nlp_deliberations.py
python build_dataset.py
python appeals.py
```

Then run the notebooks, or load `data/cnil_sanctions_enriched.csv` and `data/cnil_appeals.csv` into BigQuery and follow `sql/README.md`.

## Limits

- 256 GDPR-era fines is a small sample, and only 29 of them have a usable turnover. The multipliers are orders of magnitude, not a pricing tool.
- The CNIL weighs things that are not published (duration of the breach, number of people affected, cooperation). The model leaves about a third of the variation unexplained.
- Keyword rules can put a decision in the wrong sector or theme. They are kept simple so every result can be traced back to its source row.
- Appeals still in progress are not published, so recent sanctions look less contested than they will be.

## Tools

Python (pandas, statsmodels, scikit-learn, matplotlib), SQL (BigQuery), Tableau Public.

---

Ruoxi Wang · [GitHub](https://github.com/ruoxiwg)
