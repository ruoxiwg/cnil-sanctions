-- Number of decisions and amounts per year, split by procedure

SELECT
  year,
  COUNT(*) AS decisions,
  COUNTIF(is_simplified) AS simplified_decisions,
  COUNTIF(decision_type = 'Amende') AS fines,
  SUM(amount_eur) AS total_amount_eur,
  MAX(amount_eur) AS max_amount_eur,
  ROUND(SAFE_DIVIDE(COUNTIF(is_simplified), COUNT(*)), 2) AS share_simplified
FROM cnil.sanctions
GROUP BY year
ORDER BY year;
