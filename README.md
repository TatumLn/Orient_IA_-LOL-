# ORIENT'IA — Assistant Intelligent d'Orientation ISPM

Système intelligent d'orientation académique pour l'**Institut Supérieur Polytechnique de Madagascar (ISPM)**, construit dans le cadre du sujet clinique de conception et développement d'un outil d'aide à l'orientation scolaire et universitaire basé sur l'intelligence artificielle.

---

## Table des matières

1. [Contexte et objectifs](#contexte-et-objectifs)
2. [Architecture du système](#architecture-du-système)
3. [Méthodes et technologies utilisées](#méthodes-et-technologies-utilisées)
4. [Base de connaissances (Ontologie ISPM)](#base-de-connaissances-ontologie-ispm)
5. [Notebooks d'analyse et d'entraînement](#notebooks-danalyse-et-dentraînement)
6. [Fonctionnalités](#fonctionnalités)
7. [Structure du projet](#structure-du-projet)
8. [Installation et lancement](#installation-et-lancement)
9. [Limites et perspectives](#limites-et-perspectives)

---

## Contexte et objectifs

Le choix de l'orientation post-baccalauréat reste un défi majeur pour les lycéens malgaches. L'ISPM propose 16 filières réparties en 6 mentions, mais l'information reste dispersée et difficile d'accès.

**ORIENT'IA** résout ce problème en offrant un assistant conversationnel intelligent qui :

- Recueille progressivement le profil de l'étudiant (série BAC, notes, centres d'intérêt)
- Analyse ce profil via un système expert et un moteur RAG alimenté par Gemini API
- Recommande les filières les plus pertinentes avec justification
- Cite ses sources et reconnaît ses incertitudes
- Refuse d'inventer des formations inexistantes
- Redirige vers l'administration ISPM pour les validations officielles

Ce projet respecte les exigences du sujet clinique : hybrider un modèle de langage (Gemini) avec des techniques de retrieval-augmented generation (RAG) et un système expert à base de règles, sans entraînement de modèle custom.

---

## Architecture du système

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)               │
│  HeroView → Chat → Bubble (sources, tools_used)         │
│  Modals : ProfilWizard, Formations, Comparateur         │
│  OCR Upload → scanReleveNotes()                         │
└───────────────────────┬─────────────────────────────────┘
                        │  REST API (JSON)
                        ▼
┌─────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                      │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────────┐ │
│  │ Expert   │  │ OCR      │  │ RAG Pipeline          │ │
│  │ Engine   │  │ Service  │  │                       │ │
│  │ (rules)  │  │ (Gemini) │  │ Orchestrator → Gemini │ │
│  │          │  │          │  │ Retriever → ChromaDB   │ │
│  │ /orient  │  │ /ocr     │  │ Chunker → Corpus      │ │
│  └──────────┘  └──────────┘  └───────────────────────┘ │
└─────────────────────────────────────────────────────────┘
                        │
                        ▼
        ┌───────────────────────────────┐
        │  ChromaDB (vecteurs locaux)   │
        │  Corpus : 16 filières ISPM    │
        │  Embeddings : Gemini          │
        └───────────────────────────────┘
```

---

## Méthodes et technologies utilisées

### 1. Retrieval-Augmented Generation (RAG)

Le RAG est la méthode centrale du projet. Plutôt que de se fier uniquement aux connaissances du modèle de langage, le système **retrieve** (récupère) des documents pertinents depuis une base de connaissances locale avant de **générer** une réponse.

**Fonctionnement :**
- Le corpus pédagogique (16 fichières ISPM) est chunké et vectorisé via les **Gemini Embeddings** (`gemini-embedding-001`)
- Les vecteurs sont stockés dans **ChromaDB** (base vectorielle locale)
- À chaque requête utilisateur, le retriever calcule la similarité cosinus entre le vecteur de la requête et les vecteurs du corpus
- Les documents les plus pertinents sont injectés dans le contexte de Gemini pour générer une réponse argumentée

**Outils RAG implémentés (7 outils) :**

| Outil | Description |
|---|---|
| `rechercher_formation` | Recherche les filières correspondant à un domaine, métier ou centre d'intérêt |
| `verifier_prerequis` | Vérifie l'éligibilité d'une série BAC pour une filière donnée |
| `comparer_parcours` | Compare deux filières côte à côte (compétences, débouchés, seuils) |
| `rechercher_competences` | Trouve les filières liées à un domaine ou compétence |
| `identifier_debouches` | Retourne les débouchés professionnels d'une filière |
| `expliquer_recommandation` | Explique pourquoi une filière est recommandée pour un profil donné |
| `collecte_profil` | Recueille progressivement les informations de l'étudiant |

### 2. Système Expert (règles métier)

Le moteur expert calcule l'adéquation entre le profil étudiant et chaque filière en appliquant des règles codifiées :

- **Moyenne pondérée ISPM** : Pondération des notes selon la série BAC (C, D, S, A1, A2, L, OSE, TECHNIQUE, G) avec des coefficients officiels
- **Score par matières clés** : Each filière a des matières prépondérantes (ex : Mathématiques pour IGGLIA, SVT pour IAA)
- **Filtres d'éligibilité stricte** : Vérification de la compatibilité série BAC ↔ filière
- **Réorientations stratégiques** : Si un profil D/S a d'excellentes notes en SVT mais faibles en Maths, le système propose les filières biotech (IAA, PIP, AEE)
- **Score global** : `0.4 × moyenne_pondérée + 0.6 × moyenne_matieres_clés`

### 3. OCR (Optical Character Recognition)

Le service OCR analyse les images de relevés de notes via **Gemini 3.6 Flash** :

- Extraction automatique de l'établissement, la série, la moyenne, la mention
- Extraction détaillée de chaque matière avec note et note maximale
- Normalisation automatique des notes (conversion sur 20)
- Alimentation directe du moteur expert pour l'orientation

### 4. Modèle de langage (Gemini API)

Le projet utilise **Gemini 3.6 Flash** pour :

- **Embeddings** : `gemini-embedding-001` pour vectoriser le corpus pédagogique
- **Chat** : Génération de réponses conversationnelles augmentées par RAG
- **OCR** : Analyse d'images de relevés de notes
- **Function Calling** : LLM décide quels outils RAG appeler selon la requête

Le flow en 2 étapes :
1. Le LLM analyse la requête et décide quels outils appeler (function calls)
2. Les outils sont exécutés manuellement, les résultats retournés au LLM
3. Le LLM formule la réponse finale avec les données récupérées

### 5. Collecte progressive du profil

Le système ne demande pas toutes les informations d'un coup. Il utilise un wizard en 3 étapes :
1. **Série du BAC** → filtre les filières éligibles
2. **Notes clés** → calcule les scores d'adéquation
3. **Domaine d'intérêt** → oriente la recommandation

### 6. Reconnaissance des limites et refus d'invention

Le système est conçu pour :
- **Citer ses sources** : chaque réponse affiche les outils RAG utilisés et les sources consultées
- **Reconnaître l'incertitude** : quand les données sont insuffisantes, il le dit explicitement
- **Refuser d'inventer** : si une formation n'existe pas dans le corpus, il refuse de la créer
- **Rediriger vers l'administration** : pour les validations officielles et les cas ambigus

---

## Base de connaissances (Ontologie ISPM)

Le corpus pédagogique contient **16 filières** réparties en **6 mentions** :

| Mention | Filières | Séries BAC |
|---|---|---|
| Informatique et Télécommunications | IGGLIA, ESIIA, IMTICIA, ISAIA | C, D, S, OSE, TECHNIQUE |
| Génie Industriel | EMII, ICMP | C, S, TECHNIQUE |
| Génie Civil et Architecture | GCA | C, D, S, TECHNIQUE |
| Droit et Techniques des Affaires | CAA, EMP, FIC, DTJA | A1, A2, L, C, D, G, OSE |
| Biotechnologie et Agronomie | IAA, AEE, PIP | D, C, S |
| Tourisme | TEE, TEH | A1, A2, L, D, C, G, OSE |

Pour chaque filière, le corpus contient :
- Compétences développées
- Prérequis et seuils d'admission
- Débouchés professionnels
- Passerelles possibles
- Niveaux et diplômes (Licence → Master/Ingénieur)
- Matières clés du lycée

**Sources de données :**
1. Brochure ISPM 2024-2025 (officiel)
2. Site officiel de l'ISPM (officiel)
3. Enquête terrain ISPM : 85 réponses (71 étudiants, 14 professionnels)

---

## Notebooks d'analyse et d'entraînement

Deux notebooks Jupyter documentent la démarche scientifique du projet (analyse exploratoire, nettoyage, évaluation). Ils sont des livrables obligatoires du sujet clinique.

### 1. Exploration du dataset synthétique d'entraînement

| | |
|---|---|
| **Fichier** | `backend/data/datasets/Exploration_Donnee_Fictive.ipynb` |
| **Dataset** | `dataset_orientia_synthetique.csv` (1000 profils, 21 colonnes) |
| **Rôle** | Analyse exploratoire (EDA) du jeu de données synthétique utilisé pour entraîner le modèle ML |

**Contenu du notebook :**
- Aperçu général et structure des données (21 variables : notes, série, centres d'intérêt, métier cible)
- Analyse des valeurs manquantes — identifie les NaN structurelles (MNAR : notes de SVT/Philo/HG absentes selon la série BAC, pas des trous aléatoires)
- Distribution des séries de bac (8 séries : C, D, S, A1, A2, L, OSE, TECHNIQUE)
- Distribution des notes principales (bornes [0, 20], vérification de plausibilité statistique)
- Centres d'intérêt et matières préférées
- Documente les biais potentiels des données synthétiques

**Pourquoi c'est important :** Ce dataset est **synthétique** — généré par des règles, pas observé sur de vraies personnes. Il sert uniquement à l'**entraînement**. Le notebook prouve que les données sont plausibles et documente leurs limites.

### 2. Exploration de l'enquête terrain ISPM

| | |
|---|---|
| **Fichier** | `backend/data/Survey_data_Tsinjo/exploration_sondage.ipynb` |
| **Dataset** | `reponses_brutes.csv` → `enquete_ispm.jsonl` (85 réponses) |
| **Rôle** | Analyse du sondage réel (ground truth) pour évaluer la généralisation du modèle |

**Contenu du notebook :**
- **Méthodologie de collecte** : Google Forms, 85 réponses (71 étudiants, 14 professionnels), collecte du 26/08/2026 au 27/08/2026
- **Nettoyage des données** : suppression colonne consentement, renommage colonnes (snake_case), suppression espaces parasites, standardisation des labels
- **Analyse par décalage temporel** : croise le ressenti des étudiants (présent) avec le recul des professionnels (rétrospectif)
- **Satisfaction vs Adaptation** : les étudiants notent leur satisfaction actuelle (1-5), les professionnels notent l'adéquation formation-métier (1-5)
- **Évaluation Top-K Accuracy** : mesure si le vrai parcours apparaît dans les K premières recommandations du modèle (Top-1, Top-3, Top-5)
- **Limites et biais identifiés** : taille d'échantillon (n=85), biais d'auto-sélection, biais de reconstruction rétrospective

**Pourquoi c'est important :** Ce dataset sert de **ground truth** pour évaluer si le modèle entraîné sur des profils synthétiques généralise correctement vers de vrais profils déclarés. Il est utilisé **uniquement pour la validation**, jamais pour l'entraînement.

### Répartition des rôles des données

| Donnée | Volume | Rôle | Notebook |
|---|---|---|---|
| `dataset_orientia_synthetique.csv` | 1000 profils | **Entraînement** du modèle ML | `Exploration_Donnee_Fictive.ipynb` |
| `enquete_ispm.jsonl` | 85 réponses | **Validation** / test de généralisation | `exploration_sondage.ipynb` |

---

## Fonctionnalités

| Fonctionnalité | Description | Endpoint |
|---|---|---|
| **Chat RAG** | Conversation intelligente avec l'assistant | `POST /api/v1/chat/message` |
| **Recherche de filières** | Trouver des formations par domaine/métier | via outil RAG |
| **Vérification des prérequis** | Vérifier l'éligibilité BAC | via outil RAG |
| **Comparaison de parcours** | Comparer deux filières | via outil RAG |
| **OCR relevé de notes** | Scanner et analyser un bulletin | `POST /api/v1/ocr/scan` |
| **Évaluation d'orientation** | Calcul expert du score par filière | `POST /api/v1/orientation/evaluate` |
| **Sources traçables** | Citation des sources pour chaque réponse | dans la réponse RAG |
| **Refus d'invention** | Ne jamais inventer de formation | dans le system prompt |

---

## Structure du projet

```
Orient_IA_-LOL-/
├── backend/
│   ├── app/
│   │   ├── main.py                          # Point d'entrée FastAPI
│   │   ├── config.py                        # Configuration (GEMINI_API_KEY)
│   │   ├── api/v1/
│   │   │   ├── router.py                    # Routeur API v1
│   │   │   └── endpoints/
│   │   │       ├── chat.py                  # Endpoint chat RAG
│   │   │       ├── orientation.py           # Endpoint système expert
│   │   │       └── ocr.py                   # Endpoint OCR
│   │   └── domains/
│   │       ├── rag/                         # Pipeline RAG
│   │       │   ├── orchestrator.py          # Orchestrateur (function calling)
│   │       │   ├── retriever.py             # 6 outils RAG
│   │       │   ├── vectorstore.py           # ChromaDB vector store
│   │       │   ├── embeddings.py            # Gemini Embeddings
│   │       │   ├── chunker.py               # Corpus → documents
│   │       │   └── schemas.py               # Modèles Pydantic
│   │       ├── expert_engine/               # Système expert
│   │       │   ├── engine.py                # Moteur de scoring
│   │       │   ├── coefficients.py          # Coefficients par série BAC
│   │       │   ├── filieres.py              # Définition des filières
│   │       │   └── schemas.py               # Schémas d'entrée/sortie
│   │       └── ocr/                         # Service OCR
│   │           ├── service.py               # Extraction par Gemini
│   │           └── schemas.py               # Schéma résultat OCR
│   ├── data/
│   │   ├── Ontologie_Tsinjo/
│   │   │   ├── corpus_pedagogique.json      # Corpus RAG (16 filières)
│   │   │   ├── sources.json                 # Sources traçables
│   │   │   └── profilML.json                # Profils ML
│   │   ├── Survey_data_Tsinjo/
│   │   │   ├── exploration_sondage.ipynb    # EDA enquête terrain (85 réponses)
│   │   │   ├── enquete_ispm.jsonl           # Ground truth pour validation
│   │   │   ├── reponses_brutes.csv          # Données brutes Google Forms
│   │   │   └── test_set_features.jsonl      # Données de test
│   │   ├── datasets/
│   │   │   ├── Exploration_Donnee_Fictive.ipynb  # EDA dataset synthétique
│   │   │   └── dataset_orientia_synthetique.csv  # 1000 profils (entraînement)
│   │   ├── ispm_dataset.json                # Dataset structuré
│   │   ├── ispm_dataset.csv                 # Dataset CSV
│   │   └── generate_dataset.py              # Générateur de données
│   ├── chroma_db/                           # Persistance ChromaDB
│   ├── scripts/generate_dataset.py
│   ├── requirements.txt                     # Dépendances Python
│   ├── .env                                 # Clé API Gemini (à créer)
│   └── .env.example                         # Template .env
├── frontend/
│   └── app/
│       ├── src/
│       │   ├── App.jsx                      # Composant principal
│       │   ├── api/client.js                # Client API (fetch)
│       │   ├── components/                  # Composants UI
│       │   ├── hooks/useChat.js             # Hook chat
│       │   └── styles/                      # Tokens, animations
│       ├── vite.config.js                   # Config Vite + proxy
│       └── package.json
├── LICENSE
└── README.md
```

---

## Installation et lancement

### Prérequis

- Python 3.11+
- Node.js 18+ (avec npm)
- **Clé API Gemini** (obligatoire — voir ci-dessous)

### Obtenir une clé API Gemini (OBLIGATOIRE)

Le projet utilise l'API Gemini de Google pour le RAG, les embeddings et l'OCR. **Une clé API est obligatoire** pour que le backend fonctionne.

**Étapes :**
1. Créer un compte sur https://ai.google.dev
2. Aller dans **API Keys** et créer une nouvelle clé
3. Copier la clé (elle commence par `AIzaSy...`)

**Quota gratuit :**
- **Free tier** : 20 requêtes/jour pour `gemini-3.6-flash` — suffisant pour les tests et démos
- **Payant** : pour un usage intensif, consulter https://ai.google.dev/pricing

> **Attention** : la clé API ne doit **jamais** être commitée dans Git. Le fichier `.env` est exclu par `.gitignore`.

### Créer le fichier `.env`

Créer le fichier `backend/.env` avec le contenu suivant :

```env
PROJECT_NAME="OrientIA Backend"
API_V1_STR="/api/v1"
GEMINI_API_KEY="AIzaSy...votre_cle_ici"
```

Remplacer `AIzaSy...votre_cle_ici` par la vraie clé API obtenue sur https://ai.google.dev.

### 1. Cloner le dépôt

```bash
git clone https://github.com/TatumLn/Orient_IA_-LOL-.git
cd Orient_IA_-LOL-
```

### 2. Backend (FastAPI)

```bash
cd backend

# Créer l'environnement virtuel
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Installer les dépendances
pip install -r requirements.txt

# Configurer la clé API
copy .env.example .env
# Éditer .env et remplacer GEMINI_API_KEY par votre clé
```

### 3. Lancer le backend

```bash
# Depuis le dossier backend/ (PAS backend/app/)
uvicorn app.main:app --reload --port 8000
```

Le backend démarre sur `http://localhost:8000`.
La documentation Swagger est accessible sur `http://localhost:8000/docs`.

Lors du premier lancement, le corpus de 16 filières est automatiquement indexé dans ChromaDB.

### 4. Frontend (React + Vite)

```bash
# Dans un autre terminal
cd frontend/app

# Installer les dépendances
npm install

# Lancer le serveur de développement
npm run dev
```

Le frontend démarre sur `http://localhost:5173`.

Le Vite proxy redirige automatiquement les appels `/api/*` vers le backend `localhost:8000`.

### 5. Tester le projet

1. Ouvrir `http://localhost:5173` dans le navigateur
2. Cliquer sur "Recueillir Mon Profil" ou poser une question dans le chat
3. Tester les fonctionnalités :
   - **Chat** : "Quelles filières en informatique ?" → le RAG recherche et répond
   - **Comparaison** : "IGGLIA vs ESIIA" → comparaison détaillée
   - **Prérequis** : "Puis-je entrer en GCA avec une série D ?" → vérification
   - **OCR** : Scanner un relevé de notes → extraction + orientation
   - **Wizard** : Remplir le questionnaire de profil → scoring expert

### 6. Variables d'environnement

| Variable | Description | Défaut |
|---|---|---|
| `GEMINI_API_KEY` | Clé API Gemini (obligatoire) | — |
| `API_V1_STR` | Préfixe API | `/api/v1` |
| `PROJECT_NAME` | Nom du projet | `OrientIA Backend` |

---

## Limites et perspectives

### Limites actuelles

- **Quota Gemini free tier** : 20 requêtes/jour pour gemini-3.6-flash (suffisant pour les démos)
- **Corpus limité** : 16 filières uniquement (toutes celles de l'ISPM)
- **Pas de base de données persistante** : les conversations ne sont pas sauvegardées
- **OCR dépendant de Gemini** : nécessite une connexion internet

### Perspectives d'amélioration

- Migration vers un modèle de langage fine-tuné sur les données ISPM
- Ajout d'une base de données conversationnelle (PostgreSQL)
- Intégration d'un système de feedback utilisateur pour améliorer les recommandations
- Extension du corpus avec les programmes détaillés par niveau (L1, L2, L3)
- Déploiement en production avec authentification et rate limiting

---

## Membres du groupe

| Membre | GitHub | Rôle |
|--------|--------|------|
| RatsirofoFenosoa-Git | [GitHub](https://github.com/RatsirofoFenosoa-Git) | Backend |
| Tiji-Tahina | [GitHub](https://github.com/Tiji-Tahina) | Backend |
| njakaniavo4789 | [GitHub](https://github.com/njakaniavo4789) | Frontend |
| Devkalix | [GitHub](https://github.com/Devkalix) | Frontend React |
| TatumLn | [GitHub](https://github.com/TatumLn) | DevOps / Data Scraping |
| Toby7431 | [GitHub](https://github.com/Toby7431) | DevOps / Frontend |
| BEZARA-Donatien-Jamie| [GitHub](https://github.com/BEZARA-Donatien-Jamie) | Frontend |


---

## Vidéo de présentation

[Voir la vidéo](https://drive.google.com/file/d/1EDVcta9ukRq-6czxssqzP_ov05oWGBGr/view?usp=sharing)

**Projet OrientIA — Institut Supérieur Polytechnique de Madagascar (ISPM)**
