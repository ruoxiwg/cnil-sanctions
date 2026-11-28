# Rule-based extraction on the full text of the deliberations (Légifrance).
# extract_features() is applied to each text; the results are kept in
# raw/deliberations_features_raw.tsv so the pipeline runs without re-downloading.
# raw/deliberations_features_raw.tsv -> data/deliberations_features.csv

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw" / "deliberations_features_raw.tsv"
OUT = ROOT / "data" / "deliberations_features.csv"

KEY_ARTICLES = {
    5: "principles", 6: "lawfulness", 7: "consent", 9: "sensitive_data",
    12: "transparency", 13: "information", 15: "access", 17: "erasure", 21: "objection",
    25: "privacy_by_design", 28: "processor", 30: "records", 31: "cooperation",
    32: "security", 33: "breach_notification", 34: "breach_communication",
    35: "dpia", 37: "dpo",
}


def normalise(text):
    text = text.replace(" ", " ").replace(" ", " ").replace("’", "'")
    text = re.sub(r"\((\d[\d .]*\d)\)", r" \1 ", text)   # "(30.000)" -> "30.000"
    text = re.sub(r"\((?!…)[^)]{0,60}\)", " ", text)     # drop "(vingt-sept millions)"
    return text


def first_amount(fragment):
    m = re.search(r"(\d[\d\s.]*(?:,\d+)?)\s*(milliards?|millions?)?\s*(?:d'|de\s)?(?:euros|€)",
                  fragment, flags=re.I)
    if not m:
        return None
    num = re.sub(r"\.(?=\d{3})", "", m.group(1))
    value = float(re.sub(r"\s", "", num).replace(",", "."))
    unit = (m.group(2) or "").lower()
    if unit.startswith("milliard"):
        value *= 1e9
    elif unit.startswith("million"):
        value *= 1e6
    return value


def turnover(text):
    # sentences quoting the legal ceiling ("4 % du chiffre d'affaires") are skipped
    found = []
    for m in re.finditer(r"chiffre d'affaires[^.;]{0,220}", text, flags=re.I):
        frag = m.group(0)
        if re.search(r"excéder|pouvant|jusqu'à|le montant le plus élevé|4 %|2 %", frag, re.I):
            continue
        v = first_amount(frag)
        if v and v >= 1000:
            year = re.search(r"\b(20\d\d|19\d\d)\b", frag)
            found.append((v, year.group(1) if year else ""))
    if not found:
        return None, ""
    year = next((y for v, y in found if y), "")
    return max(v for v, y in found), year


def turnover_redacted(text):
    t = text.replace("[...]", "[…]")
    return int(bool(re.search(r"chiffre d'affaires[^.;]{0,120}\[…\]|\[…\][^.;]{0,40}chiffre d'affaires", t, re.I)))


def employees(text):
    found = [float(re.sub(r"\s", "", m.group(1)))
             for m in re.finditer(r"(\d[\d\s]{0,8}\d|\d)\s+(?:salariés|employés|collaborateurs)", text, re.I)]
    found = [v for v in found if 0 < v < 2e6]
    return max(found) if found else None


def gdpr_articles(text):
    arts = set()
    for m in re.finditer(r"articles?\s+([\d\s,\-àet°erparagphe.]{1,80}?)\s*(?:du|de ce)\s+(?:RGPD|règlement)",
                         text, flags=re.I):
        chunk = re.sub(r"paragraphes?\s*\d+", "", m.group(1))
        chunk = re.sub(r"-\d+", "", chunk)
        arts.update(int(a) for a in re.findall(r"\d+", chunk) if 1 <= int(a) <= 99)
    return sorted(arts)


def fine_in_decision(text):
    m = re.search(r"amendes? administratives? d'un montant (?:global )?de\s*[^.;]{0,60}", text, re.I)
    if m and first_amount(m.group(0)):
        return first_amount(m.group(0))
    # older texts: look in the operative part, after "décide"
    start = max(text.rfind(k) for k in ("DÉCIDE", "Décide", "décide", "DECIDE"))
    if start < 0:
        return None
    m = re.search(r"(?:sanction pécuniaire|amende)[^;]{0,80}?(\d[\d .]*\d)\s*(?:d'|de\s)?euros",
                  text[start:start + 1500], re.I)
    return float(re.sub(r"[ .]", "", m.group(1))) if m else None


def extract_features(text):
    t = normalise(text)
    ca, ca_year = turnover(t)
    return {
        "text_length": len(t),
        "turnover_eur": ca,
        "turnover_year": ca_year,
        "turnover_redacted": turnover_redacted(t),
        "employees": employees(t),
        "gdpr_articles": " ".join(map(str, gdpr_articles(t))),
        "fine_in_text_eur": fine_in_decision(t),
        "mise_en_demeure": int(bool(re.search(r"mise en demeure", t, re.I))),
        "recidive": int(bool(re.search(r"récidive|réitération", t, re.I))),
        "sensitive_data": int(bool(re.search(r"données (?:de santé|sensibles)|catégories particulières", t, re.I))),
        "minors": int(bool(re.search(r"mineurs|enfants", t, re.I))),
    }


def build():
    df = pd.read_csv(RAW, sep="\t", dtype={"id": str})
    df["legifrance_id"] = "CNILTEXT0000" + df["id"]
    df = df.drop(columns=["id", "company_name"])  # the cnil.fr table is anonymised, so names are not kept

    arts = df["gdpr_articles"].fillna("").astype(str).str.split()
    df["gdpr_articles"] = arts.map(" ".join)
    df["n_gdpr_articles"] = arts.map(len)
    for num, label in KEY_ARTICLES.items():
        df[f"art_{num:02d}_{label}"] = arts.map(lambda a, n=str(num): int(n in a))
    return df


if __name__ == "__main__":
    out = build()
    out.to_csv(OUT, index=False)
    print(len(out), "deliberations saved")
