-- One row per (decision, breach theme), then stats per theme
-- the themes are flags in the clean table, UNNEST turns them into rows

WITH gdpr_fines AS (
  SELECT *
  FROM cnil.sanctions
  WHERE regime = 'GDPR'
    AND decision_type = 'Amende'
    AND amount_eur > 0
),

themes AS (
  SELECT
    decision_id,
    amount_eur,
    is_simplified,
    t.theme
  FROM gdpr_fines,
  UNNEST([
    STRUCT('Cookies' AS theme, th_cookies AS flag),
    ('Data security', th_security),
    ('Breach notification', th_breach_notification),
    ('Direct marketing', th_prospecting),
    ('Video surveillance', th_video),
    ('Data subject rights', th_data_subject_rights),
    ('Cooperation with the CNIL', th_cooperation),
    ('Retention period', th_retention),
    ('Data minimisation', th_minimisation),
    ('Information / transparency', th_information),
    ('Lawfulness & consent', th_lawfulness_consent),
    ('Data protection officer', th_dpo),
    ('Impact assessment (DPIA)', th_dpia),
    ('Processors', th_processor),
    ('Sensitive data', th_sensitive_data),
    ('Records of processing', th_records)
  ]) AS t
  WHERE t.flag = 1
)

SELECT
  theme,
  COUNT(*) AS fines,
  ROUND(COUNT(*) / (SELECT COUNT(*) FROM gdpr_fines), 3) AS share_of_fines,
  APPROX_QUANTILES(IF(NOT is_simplified, amount_eur, NULL), 2)[OFFSET(1)] AS median_fine_ordinary_eur,
  SUM(amount_eur) AS total_eur
FROM themes
GROUP BY theme
ORDER BY fines DESC;
