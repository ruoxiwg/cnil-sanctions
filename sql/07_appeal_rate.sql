-- How often fines are taken to the Conseil d'Etat, by size of fine
-- (table cnil.appeals loaded from data/cnil_appeals.csv)

SELECT
  CASE
    WHEN s.amount_eur >= 10000000 THEN '4. 10 M€ and more'
    WHEN s.amount_eur >= 1000000 THEN '3. 1 to 10 M€'
    WHEN s.amount_eur >= 100000 THEN '2. 100 k€ to 1 M€'
    ELSE '1. under 100 k€'
  END AS fine_size,
  COUNT(*) AS fines,
  COUNTIF(a.decision_id IS NOT NULL) AS appealed,
  ROUND(100 * COUNTIF(a.decision_id IS NOT NULL) / COUNT(*), 1) AS pct_appealed
FROM cnil.sanctions AS s
LEFT JOIN cnil.appeals AS a USING (decision_id)
WHERE s.decision_type = 'Amende'
  AND s.amount_eur IS NOT NULL
GROUP BY fine_size
ORDER BY fine_size;
