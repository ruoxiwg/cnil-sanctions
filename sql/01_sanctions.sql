-- Clean view on top of the table loaded from data/cnil_sanctions_enriched.csv
-- One row per decision of the CNIL restricted committee

CREATE OR REPLACE VIEW cnil.sanctions AS
SELECT
  decision_id,
  CAST(date AS DATE) AS decision_date,
  year,
  regime,
  organisation,
  org_category,
  sector,
  simplified_procedure = 1 AS is_simplified,
  decision_type,
  amount_eur,
  with_injunction = 1 AS has_injunction,
  legifrance_url,
  turnover_eur,
  turnover_redacted = 1 AS turnover_redacted,
  fine_pct_turnover,
  n_breach_themes,
  th_cookies, th_security, th_breach_notification, th_prospecting, th_video,
  th_data_subject_rights, th_cooperation, th_retention, th_minimisation, th_information,
  th_lawfulness_consent, th_dpo, th_dpia, th_processor, th_sensitive_data, th_records
FROM cnil.sanctions_enriched;
