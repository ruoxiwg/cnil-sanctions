# ⚖️ What Does Breaking the GDPR Really Cost?

> **Personal project** · Data analysis of the sanctions of the CNIL, the French data protection authority (2011–2026)
> Who gets fined, for what, how much — and what happens when the fine is taken to court.

![Cover](images/dashboard/00_cover.png)

### 🔗 [**Explore the interactive dashboard (Tableau Public)**](https://public.tableau.com/app/profile/ruoxi.wang6272/viz/CNILSanctions/Cover)

---

## 📑 Table of Contents
1. [Business Problem](#-business-problem)
2. [Data](#-data)
3. [Methodology](#-methodology)
4. [Key Insights](#-key-insights)
5. [Takeaways](#-takeaways)
6. [Tech Stack](#-tech-stack)
7. [Repository Structure](#-repository-structure)
8. [Limitations](#-limitations)

---

## 🎯 Business Problem

The GDPR allows fines of up to **€20M or 4% of worldwide turnover**. These ceilings make the headlines, but they say little about what a company actually risks.

**Question:** *Based on the CNIL's own decisions, what is the real cost of non-compliance — and what makes a fine go up or down?*

**Deliverable:**
1. a clean dataset of every sanction published by the CNIL since 2011, enriched with the full text of the decisions,
2. a regression model that measures the effect of each factor on the fine,
3. a link with the appeals before the Conseil d'État, to see whether fines hold in court,
4. an 8-page interactive dashboard.

---

## 🗂 Data

**Sources**
- [CNIL — table of sanctions](https://www.cnil.fr/fr/les-sanctions-prononcees-par-la-cnil): date, type of organisation, breaches, decision and amount for every sanction since 2011
- [Légifrance — CNIL deliberations](https://www.legifrance.gouv.fr/): full text of the decisions, used to extract turnover, staff, GDPR articles and aggravating factors
- [Légifrance — Conseil d'État case law](https://www.legifrance.gouv.fr/): decisions ruling on appeals against CNIL sanctions

| Table | Content | Grain | Rows |
|---|---|---|---|
| `cnil_sanctions_enriched` | sanctions + fields extracted from the deliberations | 1 row per CNIL decision | **395** |
| `cnil_breach_themes_long` | breaches cited in each decision | 1 row per decision × breach theme | 982 |
| `cnil_appeals` | appeals before the Conseil d'État, linked to the sanction | 1 row per sanction appealed | **41** |
| `model_coefficients` | coefficients of the regression | 1 row per factor | 14 |

➡️ Full column descriptions: [`docs/data_dictionary.md`](docs/data_dictionary.md)

**Main preparation steps:**
- Amounts written in words parsed into numbers (*"d'un million"*, *"60 et 40 millions"*).
- Organisations grouped into **6 types** and **16 sectors**, breaches into **16 themes**, with simple keyword rules.
- **Text mining** on 132 deliberations: the turnover is found in 37 of them — it is redacted (*"[…]"*) in about 60% of GDPR-era decisions.
- Every Conseil d'État decision linked by hand to its CNIL sanction (date, reference `SAN-…`, amount), since the CNIL anonymises the organisations.

---

## 🧮 Methodology

| Step | What | Where |
|---|---|---|
| Collection | cnil.fr tables and Légifrance pages, checked row by row against the source | `raw/` |
| Cleaning | dates, amounts, organisation type, sector, breach themes | `src/parse_sanctions.py` |
| Text mining | turnover, staff, GDPR articles, aggravating factors | `src/nlp_deliberations.py` |
| Appeals | outcome of each appeal and final amount | `src/appeals.py` |
| Exploration | distributions, trends, concentration | `notebooks/01_exploratory_analysis.ipynb` |
| Model | regression on the log of the fine | `notebooks/02_fine_model.ipynb` |
| SQL | dashboard figures as BigQuery queries | `sql/` |

**The model**
- **Sample:** the 256 fines decided under the GDPR (since May 2018).
- **Target:** `log10(fine)` — amounts go from €500 to €325M, so the model works on orders of magnitude.
- **OLS with robust standard errors (HC3)**, R² = 0.66. Each coefficient is read as a **multiplier** on the fine, all else equal.
- **Check:** a random forest in repeated 5-fold cross-validation reaches R² = 0.69 and finds the same main factors.
- **Size effect:** on the 29 fines with a known turnover, regression of log(fine) on log(turnover) → **elasticity 0.62**.

➡️ Details: [`docs/methodology.md`](docs/methodology.md)

---

## 💡 Key Insights

### 1. Ten fines make up 87% of the money
- **€1.2bn** fined since the GDPR came into force, but the median ordinary fine is **€305k**.
- Since 2022 a **simplified procedure**, capped at €20,000, handles most decisions → two worlds: a few huge fines, many small ones.

![Overview](images/dashboard/01_overview.png)

### 2. Tech pays two thirds of the total
- **Tech & online services** paid 67% of all GDPR fines, far ahead of retail (16%) and telecoms (9%).
- Companies and public bodies pay hundreds of thousands in ordinary procedure; doctors, lawyers and individuals get a few thousand.

![Who pays](images/dashboard/02_who_pays.png)

### 3. Cookies are not the most common breach, but the most expensive
- Transparency and lawful basis are the breaches cited most often.
- **Cookies** are cited in 50 fines only, but carry a median fine of **€3.25M** — five times more than any other breach.

![What is sanctioned](images/dashboard/03_what_is_sanctioned.png)

### 4. Bigger companies pay more, but far less than proportionally
- When the turnover is multiplied by 10, the fine is multiplied by about **4** (elasticity 0.62).
- The median fine is **0.42% of turnover**, and no fine reaches the legal ceiling.

![Company size](images/dashboard/04_company_size.png)

### 5. The procedure weighs more than anything else
All else equal:

| Factor | Effect on the fine |
|---|---|
| Simplified procedure | **÷50** |
| Small actor (vs company) | ÷2 |
| Cookie breach | **×2.2** |
| Tech or telecom sector | **×3.1** |

Other factors (sensitive data, direct marketing, injunction, year…) are not statistically significant on this sample.

![Model](images/dashboard/05_model.png)

### 6. Big fines get appealed, and they hold
- **47%** of the fines of €10M or more were taken to the Conseil d'État, against **6%** of those under €100k.
- Of the 40 appeals judged: **35 upheld, 4 reduced, 1 annulled**. Across them, fines fell by only **5%** — almost all of it on Amazon France Logistique (€32M → €15M).
- An appeal takes about **21 months**.

![Appeals](images/dashboard/06_appeals.png)

---

## 🎯 Takeaways

![Takeaways](images/dashboard/07_takeaways.png)

> *Procedure and size set the price more than the breach itself.*

---

## ⚙️ Tech Stack

| Tool | Usage |
|---|---|
| Python (pandas, regex) | collection, cleaning, text mining of the deliberations |
| Python (statsmodels, scikit-learn) | OLS regression, random forest, cross-validation |
| Google BigQuery (SQL) | dashboard figures as reproducible queries |
| Tableau Public | 8-page interactive dashboard |

---

## 📁 Repository Structure

```
.
├── README.md
├── raw/                    # data as collected (cnil.fr, deliberations, Conseil d'État)
├── src/                    # cleaning, text mining and dataset scripts
├── data/                   # clean datasets used by the notebooks, SQL and dashboard
├── notebooks/              # 01 exploratory analysis, 02 model
├── sql/                    # BigQuery queries (see sql/README.md)
├── images/                 # notebook charts + dashboard screenshots
└── docs/
    ├── methodology.md      # collection, cleaning, model, limits
    └── data_dictionary.md  # description of every column
```

**Reproduce:**

```bash
pip install -r requirements.txt
cd src
python parse_sanctions.py && python nlp_deliberations.py && python build_dataset.py && python appeals.py
```

---

## 🔍 Limitations

- **Small sample:** 256 GDPR-era fines, only 29 with a usable turnover → the multipliers are orders of magnitude, not a pricing tool.
- **Redacted data:** the CNIL anonymises the organisations and hides the turnover in about 60% of decisions.
- **What the CNIL weighs is not all published** (duration, number of people affected, cooperation) → the model leaves a third of the variation unexplained.
- **Keyword rules** can put a decision in the wrong sector or theme; they are kept simple so that every result can be traced back to its source row.
- **Appeals in progress are not published**, so recent sanctions look less contested than they will be.

---

**Ruoxi Wang** · [GitHub](https://github.com/ruoxiwg)
