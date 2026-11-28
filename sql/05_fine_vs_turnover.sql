-- Fines whose deliberation quotes the turnover (extracted from the text)
-- GDPR ceiling: 20 M€ or 4 % of worldwide turnover, whichever is higher

SELECT
  decision_date,
  organisation,
  sector,
  amount_eur,
  turnover_eur,
  ROUND(fine_pct_turnover, 3) AS fine_pct_turnover,
  GREATEST(20000000, 0.04 * turnover_eur) AS gdpr_ceiling_eur,
  ROUND(amount_eur / GREATEST(20000000, 0.04 * turnover_eur), 3) AS share_of_ceiling,
  legifrance_url
FROM cnil.sanctions
WHERE regime = 'GDPR'
  AND decision_type = 'Amende'
  AND turnover_eur IS NOT NULL
ORDER BY fine_pct_turnover DESC;
