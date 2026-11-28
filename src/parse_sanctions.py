# Cleans the CNIL sanctions table (cnil.fr) into one row per decision.
# raw/sanctions_cnil_raw.tsv -> data/sanctions_clean.csv

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw" / "sanctions_cnil_raw.tsv"
OUT = ROOT / "data" / "sanctions_clean.csv"

GDPR_START = pd.Timestamp("2018-05-25")


def simplify(text):
    # lower case, no accents: keeps the keyword rules readable
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.replace("’", "'").lower()


def parse_date(raw):
    raw = raw.strip()
    if raw == "20/07/201":  # typo on cnil.fr (SAN-2017-011)
        raw = "20/07/2017"
    return pd.to_datetime(raw, format="%d/%m/%Y")


def to_number(s):
    # "1.000", "3 000", "1 500 000": dots and spaces are thousands separators
    return float(s.replace(" ", "").replace(".", ""))


def parse_amount(decision):
    """Returns (amount in euros, number of fines)."""
    d = simplify(decision)
    if "d'un million" in d:
        return 1_000_000.0, 1

    # two fines in one decision, e.g. "60 et 40 millions d'euros"
    m = re.search(r"(\d[\d .]*)\s+et\s+(\d[\d .]*)\s*(millions?)?\s*(?:d'|de\s)?euros", d)
    if m:
        unit = 1e6 if m.group(3) else 1
        return (to_number(m.group(1)) + to_number(m.group(2))) * unit, 2

    m = re.search(r"(\d[\d .]*(?:,\d+)?)\s*(millions?|milliards?)?\s*(?:d'|de\s)?euros?\b", d)
    if not m:
        return None, 0
    num = m.group(1).strip()
    value = float(num.replace(" ", "").replace(",", ".")) if "," in num else to_number(num)
    if m.group(2) and m.group(2).startswith("million"):
        value *= 1e6
    elif m.group(2) and m.group(2).startswith("milliard"):
        value *= 1e9
    return value, 1


def decision_type(decision):
    d = simplify(decision)
    if "liquidation" in d:
        return "Liquidation d'astreinte"
    if "amende" in d or "sanction pecuniaire" in d or "sanctions pecuniaires" in d:
        return "Amende"
    if "rappel a l'ordre" in d:
        return "Rappel à l'ordre"
    if "avertissement" in d:
        return "Avertissement"
    if "injonction" in d:
        return "Injonction"
    if re.search(r"non-lieu|non lieu|relaxe|abandon", d):
        return "Non-lieu / relaxe"
    return "Non précisé"  # one row repeats a breach in the decision column


# the organisation label starts with its type ("MEDECIN", "COMMUNE"...), hence the ^
ORG_RULES = [
    ("Individual", r"^(particulier|personne physique)"),
    ("Health practitioner", r"^(medecin|chirurgien|dentiste|orthophoniste|stomatologue|cabinet medical)"),
    ("Legal profession", r"^(avocat|notaire|cabinet d'avocats)"),
    ("Political & non-profit", r"^(association|parti politique|candidat|personnalite politique|syndicat"
                               r"|comite social|federation|union regionale|theatre)"),
    ("Public sector", r"^(ministere|commune|collectivite|universite|administration|etablissement public"
                       r"|etablissement administratif|groupe scolaire|groupement regional)"),
]

SECTOR_RULES = [
    ("Telecoms", r"telecom|telephonie|operateur|fournisseur d'acces"),
    ("Banking, insurance & payment", r"banque|bancaire|assurance|paiement|credit|cryptomonnaie"),
    ("Marketing & data brokers", r"prospection|marketing|publicit|courtier en donnees|courtage|jeux concours"
                                r"|jeux-concours|campagnes|regie|demarchage|annonceurs"),
    ("Health", r"sante|medic|pharma|hospital|soins|clinique|ambulan|biotechnolog|psychiatr"),
    ("Media & publishing", r"presse|journa|revue|periodique|radio|television|audiovisuel|edition de (?:revues|journaux)"
                         r"|editant des chaines|litteraire|principale l'edition"),
    ("Tech & online services", r"logiciel|site|internet|application|numerique|informatique|moteur de recherche"
                                 r"|reseau social|plateforme|services? en ligne|blog en ligne|portail|robot|systeme d'exploitation"
                                 r"|voix sur ip|navigateur|jeux|services technologiques|ordinateurs|annuaire|programmation"),
    ("Retail", r"commerce|vente|magasin|distribution|supermarche|superette|boutique|boulangerie"
                                r"|restaura|armurerie|optique|hotel|tourisme|casino|cosmetique|commercant"),
    ("Transport & logistics", r"transport|vehicule|vehicile|taxi|scooter|fret|livraison|logisti"),
    ("Real estate & construction", r"immobili|logement|construction|copropriet|batiment|travaux"),
    ("Energy & utilities", r"energie|electricite|gaz|isolation|eau"),
]


def org_category(org):
    o = simplify(org)
    for label, pattern in ORG_RULES:
        if re.search(pattern, o):
            return label
    return "Company"


def sector(org, category):
    if category != "Company":
        return category
    o = simplify(org)
    for label, pattern in SECTOR_RULES:
        if re.search(pattern, o):
            return label
    return "Other services"


# one flag per breach theme, read from the "manquements" column
THEMES = {
    "th_cookies": r"cookie|traceur",
    "th_security": r"securite|confidentialite|faille|fuite|libre acces",
    "th_breach_notification": r"violation de donnees|notification d'une violation|notifier une violation",
    "th_prospecting": r"prospection|34-5|demarchage",
    "th_video": r"video",
    "th_data_subject_rights": r"acces|effacement|opposition|rectification|exercice des droits"
                              r"|droits des personnes|suppression|dereferencement",
    "th_cooperation": r"cooperation|non reponse|defaut de reponse|reponse a la cnil|demandes de la cnil"
                      r"|mise en demeure|injonction|non-conformite",
    "th_retention": r"conservation",
    "th_minimisation": r"minimisation|excessi|adequa|pertinen|proportionnalit",
    "th_information": r"information|transparence",
    "th_lawfulness_consent": r"base legale|licite|liceite|consentement|loyal|illicite|finalite|formalite",
    "th_dpo": r"delegue",
    "th_dpia": r"analyse d'impact|etude d'impact",
    "th_processor": r"sous-traitant|sous traitant|responsables conjoints",
    "th_sensitive_data": r"sensible|sante|dossier medical|categories? particulieres?|categories speciales"
                         r"|infractions|biometr|religieuses|entrepots",
    "th_records": r"registre",
}


def build():
    cols = ["date_raw", "organisation_raw", "breaches", "decision", "legifrance_id"]
    df = pd.read_csv(RAW, sep="\t", names=cols, dtype=str, keep_default_na=False)

    df["date"] = df["date_raw"].map(parse_date)
    df["year"] = df["date"].dt.year
    df["regime"] = np.where(df["date"] >= GDPR_START, "GDPR", "Pre-GDPR")

    org = df["organisation_raw"]
    df["simplified_procedure"] = org.str.contains("procédure simplifiée", case=False).astype(int)
    df["organisation"] = (org.str.replace(r"\s*\(procédure simplifiée\)", "", regex=True)
                             .str.replace("*", "", regex=False).str.strip())
    df["org_category"] = df["organisation"].map(org_category)
    df["sector"] = [sector(o, c) for o, c in zip(df["organisation"], df["org_category"])]

    # 2011-2017 tables have an extra "thème" column, stored in braces in the raw file
    df["case_context"] = df["breaches"].str.extract(r"\{(.*)\}\s*$", expand=False)
    df["breaches"] = df["breaches"].str.replace(r"\s*\{.*\}\s*$", "", regex=True)

    df["decision_type"] = df["decision"].map(decision_type)
    amounts = df["decision"].map(parse_amount)
    df["amount_eur"] = [a for a, n in amounts]
    df["n_fines"] = [n for a, n in amounts]
    df["with_injunction"] = df["decision"].str.contains("injonction", case=False).astype(int)
    d = df["decision"].map(simplify)
    df["publicity"] = np.select([d.str.contains("non publique"), d.str.contains("publique")],
                                ["Non publique", "Publique"], default="")

    df["legifrance_id"] = df["legifrance_id"].replace("", np.nan)
    df["legifrance_url"] = "https://www.legifrance.gouv.fr/cnil/id/" + df["legifrance_id"]

    text = df["breaches"].map(simplify)
    for col, pattern in THEMES.items():
        df[col] = text.str.contains(pattern, regex=True).astype(int)
    df["n_breach_themes"] = df[list(THEMES)].sum(axis=1)

    df.insert(0, "decision_id", [f"CNIL-{i:04d}" for i in range(1, len(df) + 1)])
    keep = ["decision_id", "date", "year", "regime", "organisation", "org_category", "sector",
            "simplified_procedure", "breaches", "case_context", "decision", "decision_type",
            "amount_eur", "n_fines", "with_injunction", "publicity", "legifrance_id",
            "legifrance_url"] + list(THEMES) + ["n_breach_themes"]
    return df[keep]


if __name__ == "__main__":
    out = build()
    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)
    print(len(out), "decisions saved")
