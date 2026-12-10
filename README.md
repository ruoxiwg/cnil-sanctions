# ⚖️ What Does Breaking the GDPR Really Cost?

> **Personal project** · Data analysis of the sanctions of the CNIL, the French data protection authority (2011–2026)
> Who gets fined, for what, how much — and what happens when the fine is taken to court.

![Cover](https://public.tableau.com/views/CNILSanctions/Cover.png?:display_static_image=y&:showVizHome=no)

### 🔗 [**Explore the interactive dashboard (Tableau Public)**](https://public.tableau.com/app/profile/ruoxi.wang6272/viz/CNILSanctions/Cover)

---

## 📑 Table of Contents
1. [Business Problem](#-business-problem)
2. [Context in 1 minute](#-context-in-1-minute)
3. [Data](#-data)
4. [Methodology](#-methodology)
5. [Key Insights](#-key-insights)
6. [Takeaways](#-takeaways)
7. [Tech Stack](#-tech-stack)
8. [Repository Structure](#-repository-structure)
9. [Limitations](#-limitations)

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

## 📖 Context in 1 minute

- **GDPR** (General Data Protection Regulation): the European law, in force since 25 May 2018, that sets the rules for using people's personal data.
- **CNIL**: the French authority that enforces it. It can investigate organisations and sanction them: a warning, an order to comply, or a fine.
- **Ordinary vs simplified procedure**: since 2022, the CNIL can handle simple cases through a faster *simplified* procedure, where fines are capped at €20,000. Serious cases still go through the *ordinary* procedure, with no cap other than the GDPR ceiling.
- **Conseil d'État**: France's highest administrative court. It is where an organisation can challenge a CNIL sanction.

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

The dashboard has 8 pages. Each page has a descriptive title and a **Key findings** box at the bottom. Below, each page is explained in plain words: what it shows, how to read it, and what it means.

> **Two words used everywhere**
> - **Median**: the value in the middle. Half of the fines are below it, half above. It is more honest than the average here, because a few huge fines would pull the average up.
> - **Log scale**: on some charts, each step on the axis multiplies the value by 10 (€10k → €100k → €1M…). It is the only way to show a €3,000 fine and a €100M fine on the same chart.

### 1. Overview — CNIL fines at a glance, 2011–2026

![Overview](https://public.tableau.com/views/CNILSanctions/1Overview.png?:display_static_image=y&:showVizHome=no)

**What the page shows.** Four headline numbers at the top, then the number of CNIL decisions per year since 2011. Each bar is split in two: dark blue for the *ordinary* procedure, light blue for the *simplified* procedure.

**How to read it.**
- Since the GDPR came into force (May 2018), the CNIL has fined a total of **€1.2bn**.
- But **87% of that money comes from only 10 fines**, almost all against big tech platforms (Google, Shein, Amazon, Microsoft, Apple…).
- In the ordinary procedure, the "typical" fine (the median) is **€305k**.
- The bars show a turning point: from about 15 decisions a year until 2021, the CNIL went to **more than 80 a year** in 2024 and 2025. Almost all the extra decisions are light blue.

**Key findings**
- 10 fines = 87% of the €1.2bn fined since the GDPR
- Simplified procedure dominant since 2023
- Most fines now: a few thousand euros

**What it means.** The simplified procedure, created in 2022, lets the CNIL handle simple cases quickly, with fines capped at €20,000. The CNIL now sanctions many more organisations, but mostly with small fines. There are two very different worlds: a handful of huge fines that make the headlines, and hundreds of small ones that nobody hears about.

### 2. Who pays — fines by sector and type of organisation

![Who pays](https://public.tableau.com/views/CNILSanctions/2Whopays.png?:display_static_image=y&:showVizHome=no)

**What the page shows.**
- *Left:* each sector's share of all the money fined since the GDPR.
- *Right:* the median fine for each type of organisation, split by procedure (ordinary on the left, simplified on the right).

**How to read it.**
- **Tech and online services** alone paid **67%** of the total. Retail (16%) and telecoms (9%) follow; every other sector is below 4%.
- A company sanctioned in the ordinary procedure typically pays around **€390k**; in the simplified procedure, around **€10k**: almost 40 times less.
- Doctors, lawyers and private individuals typically pay a few thousand euros, whatever the procedure.

**Key findings**
- Tech & online services: two thirds of all fines
- Retail and telecoms far behind
- Individuals and small bodies: small fines, simplified procedure

**What it means.** The total is driven by a few big tech players. But for most organisations (a doctor's office, a small business, a town hall), a CNIL fine is a few thousand euros, not millions.

### 3. What is sanctioned — breaches cited in GDPR fines

![What is sanctioned](https://public.tableau.com/views/CNILSanctions/3Whatissanctioned.png?:display_static_image=y&:showVizHome=no)

**What the page shows.** A CNIL decision usually lists several breaches (for example "no information given to users" + "data kept too long"). I grouped them into 16 themes.
- *Left:* how many GDPR fines cite each theme.
- *Right:* the median fine when that theme is cited (ordinary procedure only, log scale).

**How to read it.**
- The breaches cited most often are basic ones: **not informing people** about how their data is used (104 fines) and **having no legal basis** to use the data (102 fines).
- **Cookies** (the trackers placed by websites, with or without consent) are cited in only 50 fines, but when they are, the median fine is **€3.25M**: more than five times any other theme.

**Key findings**
- Most cited: transparency and lawful basis
- Most expensive: cookies (median €3.25M)

**What it means.** The CNIL made cookies one of its priorities from 2020, and the big platforms that live on online advertising were the main target. That is where the largest fines come from.

### 4. Company size — company size and fine amount

![Company size](https://public.tableau.com/views/CNILSanctions/4Companysize.png?:display_static_image=y&:showVizHome=no)

**What the page shows.** Each dot is a fine for which the decision states the company's annual turnover (its revenue). Horizontally: the turnover. Vertically: the fine. Both axes are on a log scale. The brass line is the **legal maximum** set by the GDPR: €20M, or 4% of turnover for big companies.

**How to read it.**
- The dots go up from left to right: **bigger companies get bigger fines**.
- But the slope is gentle: when a company is **10 times bigger**, its fine is only about **4 times bigger**. Statisticians call this an *elasticity* of 0.62.
- The typical fine is **0.42% of turnover**, ten times less than the 4% everyone talks about.
- **No dot crosses the brass line**: no fine has ever reached the legal maximum.

**Key findings**
- 10× bigger company → about 4× higher fine (elasticity 0.62)
- Median fine: 0.42% of turnover, far below the 4% cap
- No fine reaches the legal ceiling

**What it means.** In proportion to their size, big companies are fined less than small ones. The "4% of turnover" threat is a ceiling, never actually used.

*Caveat:* the CNIL hides the turnover in about 60% of its decisions, so this chart is based on 29 cases only.

### 5. The model — what drives the amount of a fine

![Model](https://public.tableau.com/views/CNILSanctions/5Themodel.png?:display_static_image=y&:showVizHome=no)

**What the page shows.** The result of a statistical model (a *regression*). Its job is to separate the effect of each factor, *all else being equal*. For example: two identical cases, except that one company is in tech and the other is not. How much more does the tech company pay?

**How to read it.**
- Each dot is a **multiplier** on the fine. The vertical line at **×1** means "no effect". To the right, the factor raises the fine; to the left, it lowers it.
- **Brass dots** are reliable results (statistically significant). **Grey dots** could be due to chance: the sample is too small to conclude.

| Factor | Effect on the fine | In plain words |
|---|---|---|
| Simplified procedure | **×0.02** | about **50 times smaller** |
| Small actor (doctor, association…) vs company | ×0.5 | about **half** |
| Cookie breach | **×2.2** | about **twice as much** |
| Tech or telecom sector | **×3.1** | about **three times as much** |

**Key findings**
- Simplified procedure: fine divided by about 50
- Tech or telecom sector: about ×3 · Cookies breach: about ×2

**What it means.** The first question that sets the size of a fine is not *what* the organisation did wrong, but *which procedure* the CNIL chose. Then come the sector and the type of breach.

*Caveat:* this shows links, not causes. The CNIL uses the simplified procedure for the least serious cases, so part of the "÷50" reflects how serious the case was.

### 6. Appeals — appeals before the Conseil d'État

![Appeals](https://public.tableau.com/views/CNILSanctions/6Appeals.png?:display_static_image=y&:showVizHome=no)

**What the page shows.** A company that disagrees with its sanction can take it to the **Conseil d'État**, France's highest administrative court. The court can confirm the sanction, lower the fine or cancel it.
- *Left:* the share of fines taken to the court, by size of fine.
- *Right:* every fine of €1M or more that was challenged. Blue = confirmed, brass = reduced.

**How to read it.**
- The bigger the fine, the more often it is challenged: **6%** of fines under €100k, but **47%** of fines of €10M or more.
- The court almost always agrees with the CNIL: of the 40 cases already judged, 35 sanctions were confirmed, 4 fines were reduced and only 1 was cancelled (Google, in 2016). A 41st appeal (Groupe Canal+) is still pending.
- In total, appeals lowered the fines by only about **5%**. Almost all of it comes from one case: Amazon France Logistique, whose fine went from €32M to €15M.
- A court decision takes about **21 months**.

**Key findings**
- Appealed: about half of fines ≥ €10M vs 6% under €100k
- 40 appeals judged: 35 upheld, 4 reduced, 1 annulled
- Fines cut by ~5% overall · about 21 months per appeal

**What it means.** Going to court is expensive, so only companies with a lot at stake do it. And it rarely pays off: the CNIL's fines are solid.

---

## 🎯 Takeaways

![Takeaways](https://public.tableau.com/views/CNILSanctions/7Takeaways.png?:display_static_image=y&:showVizHome=no)

**Key takeaways**
- Procedure and size set the price more than the breach
- 10 fines = 87% of the €1.2bn fined since 2018
- Simplified procedure: fine divided by about 50
- Fines grow with size, but less than proportionally
- 35 of the 40 sanctions appealed were upheld

In one sentence: a GDPR fine is usually small, unless you are a large tech platform caught on cookies in the ordinary procedure. And once it is decided, it is very unlikely to go away in court.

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
