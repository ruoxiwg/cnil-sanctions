# Joins the sanctions table and the text features.
# -> data/cnil_sanctions_enriched.csv (one row per decision)

from pathlib import Path

import numpy as np
import pandas as pd

import nlp_deliberations
import parse_sanctions

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "cnil_sanctions_enriched.csv"


def build():
    df = parse_sanctions.build().merge(nlp_deliberations.build(), on="legifrance_id", how="left")
    df["has_deliberation"] = df["text_length"].notna().astype(int)

    # before 2019 the table often says "Sanction pécuniaire" without the amount:
    # we take it from the deliberation text
    missing = df["amount_eur"].isna() & (df["decision_type"] == "Amende")
    df.loc[missing, "amount_eur"] = df.loc[missing, "fine_in_text_eur"]
    df["amount_source"] = np.select(
        [df["amount_eur"].notna() & ~missing, df["amount_eur"].notna() & missing],
        ["cnil.fr table", "deliberation text"], default="")

    # a turnover lower than 10x the fine is the fine itself picked up by the regex
    ratio = df["turnover_eur"] / df["amount_eur"]
    df["turnover_valid"] = (df["turnover_eur"].notna() & (ratio.isna() | (ratio >= 10))).astype(int)
    df.loc[df["turnover_valid"] == 0, "turnover_eur"] = np.nan
    df["fine_pct_turnover"] = 100 * df["amount_eur"] / df["turnover_eur"]

    df["log10_amount"] = np.log10(df["amount_eur"].where(df["amount_eur"] > 0))
    df["log10_turnover"] = np.log10(df["turnover_eur"])
    df["is_fine"] = (df["decision_type"] == "Amende").astype(int)
    # the model only uses GDPR-era fines (the ceiling changed in May 2018)
    df["model_sample"] = ((df["is_fine"] == 1) & (df["regime"] == "GDPR")
                          & (df["amount_eur"] > 0)).astype(int)
    return df


THEME_LABELS = {
    "th_cookies": "Cookies", "th_security": "Data security", "th_breach_notification": "Breach notification",
    "th_prospecting": "Direct marketing", "th_video": "Video surveillance",
    "th_data_subject_rights": "Data subject rights", "th_cooperation": "Cooperation with the CNIL",
    "th_retention": "Retention period", "th_minimisation": "Data minimisation",
    "th_information": "Information / transparency", "th_lawfulness_consent": "Lawfulness & consent",
    "th_dpo": "Data protection officer", "th_dpia": "Impact assessment (DPIA)", "th_processor": "Processors",
    "th_sensitive_data": "Sensitive data", "th_records": "Records of processing",
}


def themes_long(df):
    # one row per (decision, theme cited): easier to chart in a BI tool
    keep = ["decision_id", "date", "year", "regime", "org_category", "sector",
            "simplified_procedure", "decision_type", "amount_eur"]
    long = df.melt(id_vars=keep, value_vars=list(THEME_LABELS), var_name="theme_code", value_name="cited")
    long = long[long["cited"] == 1].drop(columns="cited")
    long["theme"] = long["theme_code"].map(THEME_LABELS)
    return long.sort_values(["date", "decision_id"], ascending=[False, True])


if __name__ == "__main__":
    out = build()
    out.to_csv(OUT, index=False)
    themes_long(out).to_csv(ROOT / "data" / "cnil_breach_themes_long.csv", index=False)
    print(len(out), "rows,", out["model_sample"].sum(), "GDPR-era fines")
