# Ontologie Orient'IA — Documentation

Ce document explique l'ontologie conçue pour **valider l'entrée utilisateur**
et servir de **garde-fou (guardrails)** à un agent IA qui oriente les
utilisateurs vers les filières (parcours) qui leur sont adaptées.

Format : **JSON Schema (Draft 2020-12)**. Périmètre : **Licence (L1–L3)**
et **Master (M1–M2)**. Mode de recommandation : **score pondéré**
(non strict / fuzzy).

---

## 1. Pourquoi une ontologie ?

L'agent d'orientation prend en entrée un profil étudiant et doit produire une
recommandation de parcours. Deux risques sans ontologie :

1. **Entrée sale** — données utilisateur incomplètes ou mal typées →
   recommandations absurdes.
2. **Sortie non fiable** — l'agent « hallucine » un parcours qui n'existe pas,
   qui ne correspond pas au niveau, ou sans source.

L'ontologie répond par :
- des **schémas** qui valident chaque format de donnée ;
- des **guardrails** qui bornent et justifient la décision de l'agent.

---

## 2. Vue d'ensemble des fichiers

```
ontology/
  schemas/
    etudiant.schema.json        # entrée utilisateur (profil)
    parcours.schema.json        # offre de formation (catalogue)
    matiere.schema.json         # entité référence
    competence.schema.json      # entité référence
    debouche.schema.json        # entité référence
    source.schema.json          # provenance documentaire
    recommandation.schema.json  # SORTIE de l'agent (validée par guardrails)
  guardrails.json               # CONFIG : poids de scoring + règles G1–G6
  README.md                     # guide rapide
  validate_samples.py           # script de validation des exemples
```

---

## 3. Modèle conceptuel (classes & relations)

### 3.1 Classes

| Classe | Rôle | Alimentée par |
|--------|------|---------------|
| **Etudiant** | Profil de l'utilisateur (notes, intérêts, compétences) | `profilML.json` |
| **Parcours** | Filière pédagogique (Licence/Master) | `corpus_pedagogique.json`, `avec_LLM.json` |
| **Mention** | Département rattaché (ex : Informatique) | porté par `Parcours.mention` |
| **Matiere** | Cours enseigné | référentiel |
| **Competence** | Savoir-faire acquis/requis | référentiel |
| **Debouche** | Métier lié au parcours | référentiel |
| **Source** | Provenance des données | `sources.json`, `web_scrapping.json` |

### 3.2 Relations

```
Etudiant --prefere---------> Matiere
Etudiant --a_resultat_dans-> Matiere (note 0-20)
Etudiant --possede---------> Competence
Etudiant --souhaite-------> Debouche

Parcours --appartient_a---> Mention
Parcours --contient-------> Matiere
Parcours --developpe-----> Competence
Parcours --mene_a--------> Debouche
Parcours --a_comme_prerequis-> Prerequis
Parcours --passerelle_vers--> Parcours
Parcours --source_de------> Source
```

Ces relations sont matérialisées dans les schémas par des tableaux de chaînes
(`matieres_principales[]`, `competences_developpees[]`, `debouches[]`,
`source_ids[]`, `passerelles[]`) pour rester simples et validables.

---

## 4. Détail des schémas

### 4.1 `etudiant.schema.json` — entrée utilisateur
Champs requis : `id`, `matieres_preferees`, `resultats_scolaires`,
`competences_declarees`, `centres_interet`, `preferences_professionnelles`.

- `resultats_scolaires` : objet `{matiere: note}` avec notes bornées 0–20.
- `niveau_actuel` (`L1`–`M2`) : requis pour le guardrail **G3**, mais optionnel
  car absent des profils existants.
- `origine.satisfaction_apres_coup` : 0–5, pour la rétroaction.

### 4.2 `parcours.schema.json` — offre de formation
Champs requis : `id`, `niveau`, `mention`, `diplome`,
`matieres_principales`, `competences_developpees`, `prerequis`, `debouches`,
`source_ids`.

- `id` : code 4–6 lettres majuscules (`ISAIA`).
- `prerequis` : chaque item est **soit** une chaîne libre (extraite par LLM,
  ex. `"Licence informatique"`) **soit** un objet structuré
  `{type: diplome|matiere|competence|note, valeur, seuil?}`.
- `nom` **et** `parcours` sont acceptés comme intitulé (compatibilité avec les
  sources existantes).

### 4.3 Entités référence
`matiere`, `competence`, `debouche` : schémas légers avec `id` + libellé,
destinés à construire un référentiel contrôlé (éviter les doublons
« Machine Learning » / « ML »).

### 4.4 `source.schema.json` — provenance
`statut` ∈ {officiel, non-officiel, a-verifier} permet de pondérer la
confiance d'une recommandation selon sa source.

### 4.5 `recommandation.schema.json` — sortie agent
Valide la **production** de l'agent. Chaque recommandation porte les 5
sous-scores + `score_global` + une `justification` (≥ 20 caractères) +
`source_ids`. C'est le point où les guardrails s'appliquent.

---

## 5. Moteur de scoring (basé sur `guardrails.json`)

```
score_global = w1·score_prerequis + w2·score_notes + w3·score_interets
             + w4·score_competences + w5·score_debouches
```

Poids par défaut (somme = 1) :

| Composante | Poids | Calcul |
|------------|-------|--------|
| `score_prerequis` | 0.25 | proportion de prérequis satisfaits |
| `score_notes` | 0.20 | moyenne normalisée (0–20 → 0–1) des notes dans les matières du parcours |
| `score_interets` | 0.20 | Jaccard(centres_interet ∩ matieres_principales) |
| `score_competences` | 0.15 | overlap(etudiant.competences ∩ parcours.competences) |
| `score_debouches` | 0.20 | overlap(preferences_pro ∩ parcours.debouches) |

Tous les scores sont dans [0, 1] → `score_global` ∈ [0, 1].

---

## 6. Guardrails (règles de l'agent)

Définis dans `guardrails.json` (`regles`) et `seuils` :

| ID | Règle | Bloquant |
|----|-------|----------|
| **G1** | Rejeter un parcours si `score_prerequis < 0.5` | oui |
| **G2** | Justification non vide obligatoire (≥ 20 caractères) | oui |
| **G3** | Niveau du parcours ≥ `niveau_actuel` de l'étudiant | oui |
| **G4** | Max 5 recommandations triées par `score_global` décroissant | oui |
| **G5** | Si aucun score ≥ 0.3 → « aucune filière adaptée » + conseil | non |
| **G6** | Une `source_id` citée par recommandation | oui |

Seuils (`guardrails.json` → `seuils`) :
- `score_prerequis_min = 0.5`
- `score_global_min = 0.3`
- `max_recommandations = 5`

---

## 7. Cycle de vie d'une recommandation

```
[Profil étudiant] --(etudiant.schema.json)--> validé
        |
        v
[Moteur de scoring] lit parcours + guardrails.json
        |
        v
[Liste de (parcours, score_global)] --(G1,G3,G4,G5) filtrée/triée
        |
        v
[Recommandations] --(recommandation.schema.json, G2, G6)--> sortie finale
```

---

## 8. Validation (comment l'utiliser)

Prérequis : `pip install jsonschema`.

Valider les exemples fournis contre les schémas :

```bash
python3 ontology/validate_samples.py
```

Sortie attendue :

```
OK   corpus_pedagogique.json -> parcours.schema.json
OK   profilML.json -> etudiant.schema.json
OK   sources.json -> source.schema.json
```

Valider une nouvelle donnée manuellement :

```python
import json
from jsonschema import Draft202012Validator

schema = json.load(open("ontology/schemas/parcours.schema.json"))
data   = json.load(open("mon_parcours.json"))
Draft202012Validator(schema).validate(data)   # lève si invalide
```

---

## 9. Extension prévue

- Remplir les référentiels `matiere` / `competence` / `debouche` pour
  normaliser les libellés.
- Implémenter le moteur de scoring qui consomme `guardrails.json`
  (les poids/seuils y sont déjà configurables sans toucher au code).
- Ajouter un schéma `extraction.schema.json` pour valider la sortie LLM
  (`avec_LLM.json`) avant fusion dans le catalogue.
