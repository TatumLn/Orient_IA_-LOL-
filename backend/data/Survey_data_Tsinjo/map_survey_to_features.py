"""
Convertit une réponse d'enquête (JSON) vers le vecteur de features
attendu par le modèle ML entraîné sur données synthétiques.
Toute feature absente de l'enquête est explicitement mise à None
(jamais inventée) — le modèle/l'évaluation doit gérer ces manques.
"""

import json

# ---- Dictionnaire de normalisation des parcours ----
# À compléter avec les libellés réels de votre corpus (Phase 1)
PARCOURS_NORMALIZATION = {
    # --- Étudiants (codes exacts, both cases) ---
    "igglia": "IGGLIA",
    "isaia": "ISAIA",
    "esiia": "ESIIA",
    "imticia": "IMTICIA",
    "gca": "GCA",
    "dtja": "DTJA",
    "emii": "EMII",
    "teh": "TEH",
    "caa": "CAA",
    "pip": "PIP",
    "aee": "AEE",
    "fic": "FIC",
    "icmp": "ICMP",
    "iaa": "IAA",
    # --- Aliases ---
    "iggllia": "IGGLIA",
    "iggglia": "IGGLIA",
    "data science": "IGGLIA",
    "intelligence artificielle": "ISAIA",
    "ia": "ISAIA",
    "informatique et télécommunications": "IGGLIA",
}

# ---- Table de correspondance échelle enquête (1-5) -> note /20 ----
# Utilisée uniquement si le modèle attend des notes /20
SCALE_TO_NOTE20 = {
    1: 6,   # tranche basse
    2: 10,
    3: 13,
    4: 16,
    5: 19,
}

# Schéma complet attendu par le modèle (à ajuster avec le collègue ML)
MODEL_FEATURES = [
    "matieres_preferees",
    "resultats_scolaires",
    "competences_declarees",
    "centres_interet",
    "preferences_professionnelles",
    "environnement_travail_souhaite",
]


def normalize_parcours(raw_value: str) -> str | None:
    if not raw_value:
        return None
    key = raw_value.strip().lower()

    # 1. Match exact (students use codes like "IGGLIA")
    if key in PARCOURS_NORMALIZATION:
        return PARCOURS_NORMALIZATION[key]

    # 2. Search substring (professionals write "Igglia 2024", "ESIIA - 2017", etc.)
    for pattern, normalized in PARCOURS_NORMALIZATION.items():
        if pattern in key:
            return normalized

    return None


# def map_survey_response(survey_record: dict) -> dict:
#     """
#     survey_record: une ligne du JSONL d'enquête (format défini précédemment)
#     Retourne un dict aligné sur MODEL_FEATURES, avec None explicite si absent.
#     """
#     is_pro = survey_record.get("type") == "professionnel"

#     features = {f: None for f in MODEL_FEATURES}  # valeurs manquantes par défaut

#     if is_pro:
#         features["preferences_professionnelles"] = survey_record.get("metier_actuel")
#         # Pas de matières/résultats déclarés côté pro dans le formulaire actuel -> restent None
#         label_raw = survey_record.get("parcours_suivi")
#     else:
#         features["matieres_preferees"] = survey_record.get("matieres_preferees")

#         # Conversion échelle 1-5 -> /20 si le modèle attend des notes
#         raw_scale = survey_record.get("resultats_scolaires")
#         if raw_scale is not None:
#             try:
#                 features["resultats_scolaires"] = SCALE_TO_NOTE20.get(int(raw_scale))
#             except (ValueError, TypeError):
#                 features["resultats_scolaires"] = None

#         label_raw = survey_record.get("parcours_actuel")

#     label = normalize_parcours(label_raw)

#     return {
#         "id": survey_record.get("id"),
#         "type": survey_record.get("type"),
#         "features": features,
#         "label_true": label,
#         "label_raw": label_raw,  # conservé pour audit/debug si normalisation échoue
#         "satisfaction": survey_record.get("satisfaction") or survey_record.get("jugement_retrospectif"),
#         "usable_for_eval": label is not None,  # False si parcours non reconnu -> à traiter manuellement
#     }

def map_survey_response(survey_record: dict, min_satisfaction: int = 3) -> dict:
    """
    survey_record: une ligne du JSONL d'enquête
    min_satisfaction: seuil minimum pour considérer le label comme fiable
                       (en dessous, le "vrai parcours" ne doit pas être visé
                        comme cible car la personne elle-même le juge inadapté)
    """
    is_pro = survey_record.get("type") == "professionnel"

    features = {f: None for f in MODEL_FEATURES}

    if is_pro:
        features["preferences_professionnelles"] = survey_record.get("metier")
        label_raw = survey_record.get("parcours_suivi_annee")
        satisfaction_raw = survey_record.get("adaptation")
    else:
        features["matieres_preferees"] = survey_record.get("matieres_preferees")
        raw_scale = survey_record.get("resultats_scolaires")
        if raw_scale is not None:
            try:
                features["resultats_scolaires"] = SCALE_TO_NOTE20.get(int(raw_scale))
            except (ValueError, TypeError):
                features["resultats_scolaires"] = None
        label_raw = survey_record.get("parcours")
        satisfaction_raw = survey_record.get("satisfaction")

    label = normalize_parcours(label_raw)

    # Conversion sécurisée de la satisfaction en entier
    try:
        satisfaction = int(satisfaction_raw) if satisfaction_raw is not None else None
    except (ValueError, TypeError):
        satisfaction = None

    label_reliable = (satisfaction is not None) and (satisfaction >= min_satisfaction)

    return {
        "id": survey_record.get("id"),
        "type": survey_record.get("type"),
        "features": features,
        "label_true": label,
        "label_raw": label_raw,
        "satisfaction": satisfaction,
        "usable_for_eval": label is not None,          # parcours reconnu ?
        "label_reliable": label_reliable,               # satisfaction suffisante ?
    }

def compute_eval_subsets(mapped_records):
    all_usable = [r for r in mapped_records if r["usable_for_eval"]]
    reliable_only = [r for r in all_usable if r["label_reliable"]]

    print(f"Total mappé          : {len(mapped_records)}")
    print(f"Parcours reconnu     : {len(all_usable)}")
    print(f"Label jugé fiable    : {len(reliable_only)} (satisfaction >= 3/5)")

    return all_usable, reliable_only


def main(input_path="enquete_ispm.jsonl", output_path="test_set_features.jsonl"):
    mapped = []
    unresolved = []

    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            mapped_record = map_survey_response(record)
            mapped.append(mapped_record)
            if not mapped_record["usable_for_eval"]:
                unresolved.append(mapped_record["id"])

    with open(output_path, "w", encoding="utf-8") as f:
        for r in mapped:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"{len(mapped)} réponses mappées -> {output_path}")
    if unresolved:
        print(f"⚠️ {len(unresolved)} réponses avec parcours non reconnu (à vérifier manuellement) : {unresolved}")


if __name__ == "__main__":
    main()