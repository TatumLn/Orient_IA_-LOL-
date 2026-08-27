# Ontologie Orient'IA

Ontologie au format **JSON Schema (Draft 2020-12)** pour :
1. **Valider l'entrée utilisateur** (profil étudiant)
2. **Agir comme garde-fou (guardrails)** pour un agent IA qui oriente les
   utilisateurs vers les filières (parcours) qui leur sont adaptées.

Couvre les niveaux **Licence (L1–L3)** et **Master (M1–M2)**.
Le calcul de recommandation est **basé sur un score pondéré** (non strict).

## Structure

```
ontology/
  schemas/
    etudiant.schema.json        # entrée utilisateur
    parcours.schema.json        # offre de formation (catalogue)
    matiere.schema.json         # entité référence
    competence.schema.json      # entité référence
    debouche.schema.json        # entité référence
    source.schema.json          # provenance
    recommandation.schema.json  # SORTIE agent (validée par guardrails)
  guardrails.json               # CONFIG (données) : poids de scoring + règles G1–G6
```

> Note : `guardrails.json` est un **fichier de configuration (données)**, pas un
> JSON Schema. Il contient les poids, seuils et règles consommés par le moteur
> de scoring / les guardrails de l'agent.

## Modèle conceptuel

### Classes
- **Etudiant** : profil (notes, intérêts, compétences, préférences).
- **Parcours** : filière (matières, compétences, prérequis, débouchés, passerelles).
- **Mention** : département rattaché (ex: Informatique) — porté par `Parcours.mention`.
- **Matiere / Competence / Debouche** : entités référencées.
- **Source** : provenance documentaire.

### Relations principales
```
Etudiant --prefere--> Matiere
Etudiant --a_resultat_dans--> Matiere (note 0-20)
Etudiant --possede--> Competence
Etudiant --souhaite--> Debouche

Parcours --appartient_a--> Mention
Parcours --contient--> Matiere
Parcours --developpe--> Competence
Parcours --mene_a--> Debouche
Parcours --a_comme_prerequis--> Prerequis
Parcours --passerelle_vers--> Parcours
Parcours --source_de--> Source
```

## Scoring (guardrails.json)

```
score_global = w1*score_prerequis + w2*score_notes + w3*score_interets
             + w4*score_competences + w5*score_debouches

w = [0.25, 0.20, 0.20, 0.15, 0.20]   # total = 1
```

| Composante | Definition |
|------------|------------|
| `score_prerequis` | proportion de prérequis satisfaits (0–1) |
| `score_notes` | moyenne normalisée (0–20 → 0–1) des notes dans les matières du parcours |
| `score_interets` | Jaccard(centres_interet ∩ matieres_principales) |
| `score_competences` | overlap(etudiant.competences ∩ parcours.competences) |
| `score_debouches` | overlap(preferences_pro ∩ parcours.debouches) |

## Guardrails (agent output)

| ID | Règle |
|----|-------|
| G1 | Rejeter un parcours si `score_prerequis < 0.5` |
| G2 | Justification non vide obligatoire (≥ 20 caractères) |
| G3 | Niveau du parcours ≥ `niveau_actuel` de l'étudiant |
| G4 | Max 5 recommandations triées par `score_global` décroissant |
| G5 | Si aucun score ≥ 0.3 → « aucune filière adaptée » + conseil |
| G6 | Une `source_id` citée par recommandation |

## Validation des fichiers source

Les fichiers d'exemple du dossier parent sont validables :
- `corpus_pedagogique.json` → `parcours.schema.json`
- `profilML.json` → `etudiant.schema.json`
- `sources.json` → `source.schema.json`

Exemple (Python, jsonschema) :
```python
import json, jsonschema
schema = json.load(open("ontology/schemas/parcours.schema.json"))
data   = json.load(open("corpus_pedagogique.json"))
jsonschema.validate(data, schema)
```
