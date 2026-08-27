"""
DOCUMENTATION DES RÈGLES ET BIAIS DU DATASET SYNTHÉTIQUE (ORIENT'IA)

1. RÈGLES DE GÉNÉRATION DE DONNÉES :
   - Relevé de Notes Bac (OCR Alignment) : Génération de notes sur 20 selon les coefficients officiels 
     des séries (A1, A2, C, D, L, OSE, S, Technique). Les matières absentes sont représentées par 'None'.
   - Bonification LV2 : Calculée uniquement si l'option est présente et si la note > 10 (Points = note - 10).
   - Intérêts et Projets : Choix aléatoires mais avec distributions représentatives.
   - Métier Ciblé : Tirage aléatoire uniforme parmi la liste complète de métiers tous domaines confondus,
     indépendamment de la série suivie au lycée.

2. BIAIS INTRODUITS ET LIMITES :
   - Biais de Découplage Métier-Série : L'attribution totalement aléatoire des métiers cibles simule 
     l'indécision ou le manque d'information de certains étudiants (ex: un bac L ciblant un métier de génie civil), 
     ce qui constitue un cas d'usage réaliste à traiter pour l'assistant ORIENT'IA.
   - Biais d'Auto-Déclaration : Les intérêts et projets sont déclaratifs, avec une probabilité que 
     l'étudiant surestime ses aptitudes.
"""

import pandas as pd
import numpy as np

np.random.seed(42)
n_samples = 1000

# 1. Grille des coefficients par série du Baccalauréat
COEFFS = {
    'A1': {'malagasy': 4, 'francais': 3, 'anglais': 2, 'hg': 4, 'philo': 4, 'maths': 1, 'spc': 1, 'svt': 1, 'ses': None, 'eps': 1},
    'A2': {'malagasy': 4, 'francais': 2, 'anglais': 1, 'hg': 4, 'philo': 4, 'maths': 3, 'spc': 2, 'svt': 2, 'ses': None, 'eps': 1},
    'C':  {'malagasy': 3, 'francais': 2, 'anglais': 1, 'hg': 2, 'philo': 2, 'maths': 5, 'spc': 5, 'svt': 2, 'ses': None, 'eps': 1},
    'D':  {'malagasy': 3, 'francais': 2, 'anglais': 1, 'hg': 2, 'philo': 2, 'maths': 4, 'spc': 4, 'svt': 4, 'ses': None, 'eps': 1},
    'L':  {'malagasy': 6, 'francais': 5, 'anglais': 5, 'hg': 4, 'philo': 5, 'maths': 1, 'spc': 1, 'svt': 1, 'ses': 2,    'eps': 2},
    'OSE':{'malagasy': 3, 'francais': 3, 'anglais': 2, 'hg': 6, 'philo': 3, 'maths': 5, 'spc': 1, 'svt': 1, 'ses': 6,    'eps': 2},
    'S':  {'malagasy': 3, 'francais': 2, 'anglais': 2, 'hg': 2, 'philo': 2, 'maths': 6, 'spc': 6, 'svt': 6, 'ses': 1,    'eps': 2},
    'TECHNIQUE': {'malagasy': 2, 'francais': 2, 'anglais': 2, 'hg': None, 'philo': None, 'maths': 3, 'spc': 3, 'svt': None, 'ses': None, 'eps': 1}
}

series_list = ['A1', 'A2', 'C', 'D', 'L', 'OSE', 'S', 'TECHNIQUE']
probs_series = [0.08, 0.08, 0.20, 0.20, 0.08, 0.12, 0.20, 0.04]

# Listes d'options pour les variables déclaratives
LISTE_MATIERES = ['Mathématiques', 'Algorithmique', 'Physique', 'Gestion', 'Économie', 'Français', 'Anglais']
LISTE_INTERETS = ['IA & Data', 'Développement Web/Mobile', 'Cybersécurité', 'Finance & Comptabilité', 'Marketing & Stratégie', 'Réseaux Systems']
LISTE_PROJETS = ['Application Web/Mobile', 'Analyse de Données Excel/Python', 'Montage Réseau', 'Gestion d\'un Projet/Club', 'Aucun']

# Liste complète des métiers cibles
LISTE_METIERS = [
    "Développeur Web/Mobile", "Ingénieur Génie Logiciel", "Consultant IA", "Administrateur de Base de Données",
    "Chef de projet informatique", "Ingénieur Électronique", "Administrateur Réseaux & Télécoms",
    "Ingénieur Systèmes Embarqués", "Spécialiste IoT / IA matérielle", "Développeur Multimédia / Web",
    "Designer UI/UX", "Ingénieur Télécom & TIC", "Spécialiste Média Numérique & IA", "Data Scientist / Data Analyst",
    "Ingénieur en Statistique Appliquée", "Actuaire", "Analyste Quantitatif (Banques/Assurances)",
    "Ingénieur Électromécanique", "Responsable de Maintenance Industrielle", "Ingénieur en Automatisme & Robotique",
    "Chef de Projet Industriel", "Ingénieur Procédés Chimiques", "Ingénieur Minier", "Ingénieur Pétrolier",
    "Responsable Qualité & Sécurité Industrielle", "Ingénieur Génie Civil", "Architecte / Projeteur",
    "Conducteur de Travaux", "Expert en BTP", "Urbaniste", "Responsable Marketing / Commercial",
    "Manager des Ventes", "Chef de Produit", "Consultant en Stratégie d'Entreprise", "Chef de Projet (ONG / Entreprises)",
    "Analyste Économique", "Consultant en Développement", "Responsable Planification", "Comptable / Chef Comptable",
    "Auditeur Financier", "Contrôleur de Gestion", "Directeur Financier (CFO)", "Juriste d'Entreprise",
    "Conseiller Juridique", "Spécialiste Contentieux & Contrats", "Consultant en Droit des Affaires",
    "Ingénieur Agroalimentaire", "Responsable Qualité & Sécurité Alimentaire", "Chef de Production Alimentaire",
    "Chercheur en R&D Alimentaire", "Ingénieur Agronome", "Conseiller Agricole", "Promoteur Agri-business",
    "Chef d'Exploitation Agricole/Élevage", "Ingénieur Pharmacologue", "Responsable Labo Pharmaceutique",
    "Chercheur en Phyto-médicaments", "Contrôleur de Qualité Médicamenteuse", "Guide Écotouristique",
    "Gestionnaire de Réserves / Parcs", "Chef de Projet Écotourisme", "Consultant Environnement & Tourisme",
    "Manager d'Hôtel / Resort", "Directeur de Restauration", "Organisateur d'Événements (MICE)", "Agent de Voyages / Tour Opérateur"
]

data = []

for i in range(n_samples):
    serie = np.random.choice(series_list, p=probs_series)
    grid = COEFFS[serie]
    
    row = {'id_etudiant': f"ETU_{i+1:04d}", 'serie': serie}
    
    total_points = 0.0
    total_coeffs = 0
    
    # 2. Génération des notes d'après l'OCR/Bac sur 20
    for matiere, coeff in grid.items():
        if coeff is None:
            row[f'note_{matiere}'] = None
        else:
            if serie in ['C', 'S'] and matiere in ['maths', 'spc', 'svt']:
                note = np.clip(np.random.normal(13.5, 3.0), 0, 20)
            elif serie in ['L', 'A1', 'A2'] and matiere in ['francais', 'malagasy', 'philo', 'anglais']:
                note = np.clip(np.random.normal(13.0, 3.0), 0, 20)
            else:
                note = np.clip(np.random.normal(10.5, 3.5), 0, 20)
                
            note = round(float(note), 2)
            row[f'note_{matiere}'] = note
            total_points += note * coeff
            total_coeffs += coeff
            
    # 3. Bonification LV2
    has_bonif = np.random.choice([True, False], p=[0.4, 0.6])
    if has_bonif:
        note_lv2 = round(float(np.clip(np.random.normal(11, 4), 0, 20)), 2)
        bonif_points = note_lv2 - 10.0 if note_lv2 > 10.0 else 0.0
        row['note_lv2_option'] = note_lv2
        row['bonification_lv2'] = round(bonif_points, 2)
        total_points += bonif_points
    else:
        row['note_lv2_option'] = None
        row['bonification_lv2'] = 0.0

    # 4. Moyenne Générale
    row['moyenne_generale'] = round(total_points / total_coeffs, 2)
    
    # 5. Caractéristiques déclaratives
    nb_matieres = np.random.randint(1, 4)
    matieres_choisies = np.random.choice(LISTE_MATIERES, size=nb_matieres, replace=False)
    row['matieres_preferees'] = ", ".join(matieres_choisies)
    
    row['centre_interet_principal'] = np.random.choice(LISTE_INTERETS)
    row['niveau_interet_technique'] = np.random.randint(1, 6)
    row['projet_realise'] = np.random.choice(LISTE_PROJETS, p=[0.3, 0.25, 0.15, 0.15, 0.15])
    
    # Métier ciblé tiré aléatoirement
    row['metier_cible'] = np.random.choice(LISTE_METIERS)

    data.append(row)

# DataFrame final et sauvegarde
df_orientia_dataset = pd.DataFrame(data)
df_orientia_dataset.to_csv('dataset_orientia_synthetique.csv', index=False)

print("Dataset synthétique avec métier ciblé aléatoire généré avec succès !")
print(df_orientia_dataset[['id_etudiant', 'serie', 'moyenne_generale', 'matieres_preferees', 'metier_cible']].head())