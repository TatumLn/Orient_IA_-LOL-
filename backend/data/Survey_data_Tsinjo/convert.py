import pandas as pd
import json

df = pd.read_csv("reponses_brutes.csv")

COL_RENAME = {
    "Timestamp": "timestamp",
    "Êtes-vous actuellement étudiant(e) ou déjà en poste professionnellement ?": "type",
    "Parcours/mention actuel": "parcours",
    "Matières préférées avant l'ISPM": "matieres_preferees",
    "Résultats scolaires approximatifs (maths/info)": "resultats_scolaires",
    "Qu'est-ce qui vous a motivé à choisir ce parcours ?": "motivation",
    "Satisfaction actuelle de ce choix": "satisfaction",
    "Parcours suivi + année de diplôme": "parcours_suivi_annee",
    "Métier exercé aujourd'hui": "metier",
    "Ce parcours était-il adapté à votre métier actuel ?": "adaptation",
    "Que changeriez-vous, avec le recul ?": "changement",
}

df = df.rename(columns=COL_RENAME)

consent_col = [c for c in df.columns if "consentement" in c.lower()]
df = df.drop(columns=consent_col)

text_cols = df.select_dtypes(include="object").columns
for col in text_cols:
    df[col] = df[col].str.strip()

TYPE_MAP = {
    "Professionnel(le) (diplômé ISPM)": "professionnel",
    "Étudiant(e)": "etudiant",
}
df["type"] = df["type"].map(TYPE_MAP)

df["resultats_scolaires"] = pd.to_numeric(df["resultats_scolaires"], errors="coerce")
df["satisfaction"] = pd.to_numeric(df["satisfaction"], errors="coerce")
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

records = []
for i, row in df.iterrows():
    record = {"id": f"reponse_{i+1:04d}"}
    for col in df.columns:
        val = row[col]
        if pd.isna(val):
            record[col] = None
        elif isinstance(val, pd.Timestamp):
            record[col] = val.isoformat()
        else:
            record[col] = val
    records.append(record)

with open("enquete_ispm.jsonl", "w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"{len(records)} réponses converties → enquete_ispm.jsonl")
