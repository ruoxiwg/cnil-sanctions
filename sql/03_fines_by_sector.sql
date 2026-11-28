-- GDPR-era fines by type of organisation
-- median = APPROX_QUANTILES(x, 2)[OFFSET(1)] in BigQuery

WITH gdpr_fines AS (
  SELECT *
  FROM cnil.sanctions
  WHERE regime = 'GDPR'
    AND decision_type = 'Amende'
    AND amount_eur > 0
)

SELECT
  sector,
  COUNT(*) AS fines,
  COUNTIF(NOT is_simplified) AS ordinary_fines,
  APPROX_QUANTILES(amount_eur, 2)[OFFSET(1)] AS median_fine_eur,
  SUM(amount_eur) AS total_eur,
  ROUND(SUM(amount_eur) / SUM(SUM(amount_eur)) OVER (), 3) AS share_of_total
FROM gdpr_fines
GROUP BY sector
ORDER BY total_eur DESC;
