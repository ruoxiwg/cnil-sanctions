-- Headline numbers for the dashboard (GDPR era)

WITH gdpr AS (
  SELECT *
  FROM cnil.sanctions
  WHERE regime = 'GDPR'
),

ranked AS (
  SELECT
    amount_eur,
    ROW_NUMBER() OVER (ORDER BY amount_eur DESC) AS rank_desc
  FROM gdpr
  WHERE decision_type = 'Amende' AND amount_eur > 0
)

SELECT
  (SELECT COUNT(*) FROM gdpr) AS decisions,
  (SELECT COUNTIF(decision_type = 'Amende') FROM gdpr) AS fines,
  (SELECT SUM(amount_eur) FROM ranked) AS total_fined_eur,
  (SELECT APPROX_QUANTILES(amount_eur, 2)[OFFSET(1)] FROM ranked) AS median_fine_eur,
  (SELECT ROUND(SUM(IF(rank_desc <= 10, amount_eur, 0)) / SUM(amount_eur), 3) FROM ranked) AS top10_share,
  (SELECT ROUND(COUNTIF(is_simplified) / COUNT(*), 3) FROM gdpr WHERE year >= 2023) AS simplified_share_since_2023,
  (SELECT ROUND(AVG(IF(turnover_redacted, 1, 0)), 3) FROM gdpr WHERE legifrance_url IS NOT NULL) AS turnover_redacted_share;
