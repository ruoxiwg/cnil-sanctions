# Appeals before the Conseil d'Etat against CNIL sanctions.
# raw/conseil_etat_raw.tsv was filled by hand from Legifrance (one row per sanction appealed)
# -> data/cnil_appeals.csv

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw" / "conseil_etat_raw.tsv"
OUT = ROOT / "data" / "cnil_appeals.csv"


def build():
    ce = pd.read_csv(RAW, sep="\t", dtype=str)
    ce["ce_date"] = pd.to_datetime(ce["ce_date"], dayfirst=True)
    ce["ce_url"] = "https://www.legifrance.gouv.fr/ceta/id/" + ce["legifrance_id"]

    sanctions = pd.read_csv(ROOT / "data" / "cnil_sanctions_enriched.csv")
    cols = ["decision_id", "date", "year", "regime", "org_category", "sector",
            "simplified_procedure", "decision_type", "amount_eur"]
    df = ce.merge(sanctions[cols], on="decision_id", how="left")

    # two old fines have no amount in the cnil.fr table, the appeal gives it
    df["initial_amount_eur"] = df["amount_eur"].fillna(pd.to_numeric(df["amount_if_missing"]))

    # final amount: unchanged if upheld, 0 if annulled, unknown while pending
    df["final_amount_eur"] = pd.to_numeric(df["final_amount_eur"])
    upheld = df["outcome"] == "Upheld"
    df.loc[upheld, "final_amount_eur"] = df.loc[upheld, "initial_amount_eur"]
    df["reduction_eur"] = df["initial_amount_eur"] - df["final_amount_eur"]
    df["reduction_pct"] = 100 * df["reduction_eur"] / df["initial_amount_eur"]
    df["months_to_decision"] = ((df["ce_date"] - pd.to_datetime(df["date"])).dt.days / 30.44).round(1)

    df = df.rename(columns={"date": "cnil_decision_date", "year": "cnil_year"})
    keep = ["decision_id", "cnil_decision_date", "cnil_year", "cnil_ref", "appellant",
            "regime", "org_category", "sector", "simplified_procedure", "decision_type",
            "initial_amount_eur", "ce_date", "ce_number", "outcome", "final_amount_eur",
            "reduction_eur", "reduction_pct", "months_to_decision", "note", "ce_url"]
    return df[keep].sort_values("cnil_decision_date")


if __name__ == "__main__":
    out = build()
    out.to_csv(OUT, index=False)
    print(len(out), "appeals")
    print(out["outcome"].value_counts())
