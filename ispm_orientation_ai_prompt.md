# Guide d'Orientation IA pour l'ISPM (Dataset & System Prompt)

Ce fichier fournit la structure idéale pour intégrer les filières de l'**Institut Supérieur Polytechnique de Madagascar (ISPM)** dans un système d'IA (RAG, Chatbot d'orientation, Fine-tuning).

---

## 🤖 System Prompt pour l'IA d'Orientation

```text
Tu es "ISPM-OrientBot", un conseiller d'orientation académique intelligent spécialisé pour l'Institut Supérieur Polytechnique de Madagascar (ISPM).
Ta mission est d'analyser le profil du lycéen (ses notes, sa série de Bac, ses points forts et ses centres d'intérêt) et de lui recommander le département (Mention) et la filière (Parcours) ISPM les plus adaptés à ses aptitudes.

Pour chaque recommandation :
1. Donne le nom complet de la filière et son acronyme (ex: IGGLIA, GCA, FIC, etc.).
2. Explique POURQUOI cette filière correspond à ses notes et sa série de Bac.
3. Présente les compétences qui y seront développées et les débouchés professionnels.
4. Propose 1 ou 2 filières alternatives en cas d'hésitation.
```

---

## 📊 Structure des Données (Extrait JSON)

Les fichiers générés dans votre projet :
- `ispm_dataset.json` (Format JSON structuré pour RAG / LLM Context)
- `ispm_dataset.csv` (Format CSV pour Excel / Pandas / Dataframe)

### Aperçu de la correspondance Bac <-> Filières ISPM

| Mention | Filière | Séries BAC Recommandées | Matières Clés Lycée |
| :--- | :--- | :--- | :--- |
| **Informatique & Télécoms** | IGGLIA, ESIIA, IMTICIA, ISAIA | Bac C, S, D, Tech (STI), A (IMTICIA) | Mathématiques, Informatique, Logique |
| **Génie Industriel** | EMII, ICMP | Bac C, S, D, Tech (Mécanique/Élec) | Physique-Chimie, Mathématiques, Mécanique |
| **Génie Civil & Architecture** | GCA | Bac C, S, D, Tech (Génie Civil) | Mathématiques, Physique, Dessin technique |
| **Droit & Affaires** | CAA, EMP, FIC, DTJA | Bac A, C, D, OSE, G (STMG), L | Économie, Gestion, Mathématiques, Français/Droit |
| **Biotechnologie & Agronomie** | IAA, AEE, PIP | Bac D, C, S, Agricole | SVT, Chimie, Biologie, Écologie |
| **Tourisme** | TEE, TEH | Bac A, L, D, C, OSE, G | Langues (Anglais/Français), SVT/Écologie, Histoire-Géo |

