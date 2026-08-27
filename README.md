# OrientIA - Système d'Orientation IA (ISPM)

**OrientIA** est un système intelligent d'orientation académique conçu pour guider les futurs étudiants dans le choix de leur parcours et filière à l'**Institut Supérieur Polytechnique de Madagascar (ISPM)**.

L'IA analyse le profil du lycéen (notes, série de Bac, points forts et centres d'intérêt) afin de recommander la mention et la filière la plus adaptée à ses aptitudes.

---

## 📂 Structure du Dépôt

* `backend/data/ispm_dataset.json` : Dataset structuré au format JSON contenant toutes les mentions, filières (IGGLIA, ESIIA, GCA, FIC, etc.), matières clés, séries de Bac recommandées et débouchés.
* `backend/data/ispm_dataset.csv` : Dataset au format CSV pour l'analyse de données avec Pandas ou Excel.
* `backend/data/generate_dataset.py` : Script Python permettant de régénérer et enrichir les jeux de données.
* `backend/data/ispm_orientation_ai_prompt.md` : Guide d'intégration RAG / LLM et System Prompt pour l'IA d'orientation.

---

## 🎯 Mentions & Filières Couvertes

1. **Informatique et Télécommunications** : IGGLIA, ESIIA, IMTICIA, ISAIA
2. **Génie Industriel** : EMII, ICMP
3. **Génie Civil et Architecture** : GCA
4. **Droit et Techniques des Affaires** : CAA, EMP, FIC, DTJA
5. **Biotechnologie et Agronomie** : IAA, AEE, PIP
6. **Tourisme** : TEE, TEH

---

## 🛠️ Configuration Git

Ce dépôt est lié au dépôt distant GitHub :
`https://github.com/TatumLn/Orient_IA_-LOL-.git`

---

### 🚀 Auteur
Projet OrientIA - Institut Supérieur Polytechnique de Madagascar (ISPM).
