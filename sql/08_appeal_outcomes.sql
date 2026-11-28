-- What the Conseil d'Etat decided, for the appeals already judged

SELECT
  outcome,
  COUNT(*) AS appeals,
  SUM(initial_amount_eur) AS initial_amount_eur,
  SUM(final_amount_eur) AS final_amount_eur,
  SUM(reduction_eur) AS reduction_eur,
  ROUND(AVG(months_to_decision), 1) AS avg_months
FROM cnil.appeals
WHERE outcome != 'Pending'
GROUP BY outcome
ORDER BY appeals DESC;
