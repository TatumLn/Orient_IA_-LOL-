import json
import csv
import os

data = [
    # 1. INFORMATIQUE ET TELECOMMUNICATIONS
    {
        "mention": "Informatique et Télécommunications",
        "code_filiere": "IGGLIA",
        "nom_filiere": "Informatique de Gestion, Génie Logiciel et Intelligence Artificielle",
        "description": "Filière axée sur la formation d'Ingénieurs et de Techniciens Supérieurs capables de maîtriser toutes les techniques informatiques relatives à la gestion des entreprises, au développement logiciel et aux applications modernes d'intelligence artificielle.",
        "bac_recommande": ["Bac C", "Bac D", "Bac S", "Bac Technique/STI"],
        "matieres_cles": ["Mathématiques", "Informatique/Algorithmique", "Anglais", "Logique"],
        "profil_eleve": "Élève logique, attiré par la programmation, le développement de logiciels, les bases de données et la gestion informatisée des entreprises.",
        "debouches": ["Développeur Web/Mobile", "Ingénieur Génie Logiciel", "Consultant IA", "Administrateur de Base de Données", "Chef de projet informatique"]
    },
    {
        "mention": "Informatique et Télécommunications",
        "code_filiere": "ESIIA",
        "nom_filiere": "Électronique, Système Informatique et Intelligence Artificielle",
        "description": "Formation d'Ingénieurs et Techniciens Supérieurs maîtrisant l'électronique, la structure des ordinateurs, les systèmes embarqués, les réseaux de télécommunication et l'intelligence artificielle appliquée à l'électronique.",
        "bac_recommande": ["Bac C", "Bac S", "Bac Technique (Électronique/Électrotechnique)"],
        "matieres_cles": ["Physique-Chimie", "Mathématiques", "Informatique", "Électronique"],
        "profil_eleve": "Élève passionné par les composants électroniques, les circuits, les télécoms, le matériel informatique (hardware) et les systèmes intelligents.",
        "debouches": ["Ingénieur Électronique", "Administrateur Réseaux & Télécoms", "Ingénieur Systèmes Embarqués", "Spécialiste IoT / IA matérielle"]
    },
    {
        "mention": "Informatique et Télécommunications",
        "code_filiere": "IMTICIA",
        "nom_filiere": "Informatique Multimédia, Technologie de L'information et de la Communication et Intelligence Artificielle",
        "description": "Filière dont la finalité est la formation des étudiants dans l'informatique multimédia, les réseaux télécoms, la création numérique, le web interactif et les nouvelles technologies d'IA.",
        "bac_recommande": ["Bac C", "Bac D", "Bac S", "Bac A", "Bac OSE"],
        "matieres_cles": ["Informatique", "Mathématiques", "Design/Arts visuels", "Anglais"],
        "profil_eleve": "Élève créatif et féru de technologie, intéressé par la création multimédia, le design d'interfaces, le web dynamique et le traitement de données audiovisuelles.",
        "debouches": ["Développeur Multimédia / Web", "Designer UI/UX", "Ingénieur Télécom & TIC", "Spécialiste Média Numérique & IA"]
    },
    {
        "mention": "Informatique et Télécommunications",
        "code_filiere": "ISAIA",
        "nom_filiere": "Informatique, Statistique Appliquée et Intelligence Artificielle",
        "description": "Cursus focalisé sur l'application des méthodes statistiques et informatiques avancées dans divers domaines de l'économie, de la banque et de la data science.",
        "bac_recommande": ["Bac C", "Bac D", "Bac S", "Bac OSE"],
        "matieres_cles": ["Mathématiques", "Statistiques", "Informatique", "Économie"],
        "profil_eleve": "Élève avec un très bon niveau en mathématiques et analyse quantitative, passionné par la Data Science, l'analyse de données et la modélisation prédictive.",
        "debouches": ["Data Scientist / Data Analyst", "Ingénieur en Statistique Appliquée", "Actuaire", "Analyste Quantitatif (Banques/Assurances)"]
    },

    # 2. GENIE INDUSTRIEL
    {
        "mention": "Génie Industriel",
        "code_filiere": "EMII",
        "nom_filiere": "Électro-Mécanique et Informatique Industrielle",
        "description": "Formation de jeunes capables de maîtriser l'électromécanique, les systèmes automatisés, l'informatique industrielle et la robotique pour le développement industriel.",
        "bac_recommande": ["Bac C", "Bac S", "Bac Technique (Génie Mécanique / Électrotechnique)"],
        "matieres_cles": ["Physique-Chimie", "Mathématiques", "Mécanique", "Électricité"],
        "profil_eleve": "Élève curieux du fonctionnement des machines, de la mécanique, de l'automatisme industriel et des usines modernes.",
        "debouches": ["Ingénieur Électromécanique", "Responsable de Maintenance Industrielle", "Ingénieur en Automatisme & Robotique", "Chef de Projet Industriel"]
    },
    {
        "mention": "Génie Industriel",
        "code_filiere": "ICMP",
        "nom_filiere": "Industries Chimiques, Minières et Pétrolières",
        "description": "Filière dédiée à l'apprentissage et la maîtrise des procédés d'extraction, de transformation et de raffinage dans les secteurs de la chimie, des mines et du pétrole.",
        "bac_recommande": ["Bac C", "Bac D", "Bac S"],
        "matieres_cles": ["Chimie", "Physique", "Géologie / Géosciences", "Mathématiques"],
        "profil_eleve": "Élève passionné par la chimie, la géologie, l'exploitation des ressources naturelles et les procédés d'ingénierie chimique.",
        "debouches": ["Ingénieur Procédés Chimiques", "Ingénieur Minier", "Ingénieur Pétrolier", "Responsable Qualité & Sécurité Industrielle"]
    },

    # 3. GENIE CIVIL ET ARCHITECTURE
    {
        "mention": "Génie Civil et Architecture",
        "code_filiere": "GCA",
        "nom_filiere": "Génie Civil et Architecture",
        "description": "Formation de jeunes capables de concevoir, dimensionner et diriger des travaux d'infrastructure, de bâtiments, d'ouvrages d'art et d'aménagement urbain et rural.",
        "bac_recommande": ["Bac C", "Bac D", "Bac S", "Bac Technique (Génie Civil)"],
        "matieres_cles": ["Mathématiques", "Physique (Statique/Résistance des matériaux)", "Dessin Technique", "Géométrie"],
        "profil_eleve": "Élève intéressé par les grandes constructions, le dessin d'architecture, la conduite de chantier, le calcul de structures et l'aménagement urbain.",
        "debouches": ["Ingénieur Génie Civil", "Architecte / Projeteur", "Conducteur de Travaux", "Expert en BTP", "Urbaniste"]
    },

    # 4. DROIT ET TECHNIQUES DES AFFAIRES
    {
        "mention": "Droit et Techniques des Affaires",
        "code_filiere": "CAA",
        "nom_filiere": "Commerce et Administration des Affaires",
        "description": "Formation basée sur le marketing, les techniques commerciales, l'organisation et le management moderne des entreprises dans un contexte mondialisé.",
        "bac_recommande": ["Bac A", "Bac C", "Bac D", "Bac G / STMG", "Bac OSE"],
        "matieres_cles": ["Économie", "Gestion", "Marketing", "Français / Anglais", "Communication"],
        "profil_eleve": "Élève communicatif, dynamique, intéressé par le commerce, la vente, le marketing digital et la gestion d'entreprise.",
        "debouches": ["Responsable Marketing / Commercial", "Manager des Ventes", "Chef de Produit", "Consultant en Stratégie d'Entreprise"]
    },
    {
        "mention": "Droit et Techniques des Affaires",
        "code_filiere": "EMP",
        "nom_filiere": "Économie et Management de Projet",
        "description": "Filière formant des économistes et des managers capables de réaliser des analyses économiques rigoureuses et de monter, gérer et évaluer des projets publics ou privés.",
        "bac_recommande": ["Bac C", "Bac D", "Bac A", "Bac OSE", "Bac G"],
        "matieres_cles": ["Économie", "Mathématiques financières", "Gestion de projets", "Sociologie/Sciences sociales"],
        "profil_eleve": "Élève méthodique avec une vision globale des enjeux socio-économiques, aimant la planification, l'analyse financière et la gestion d'équipe.",
        "debouches": ["Chef de Projet (ONG / Entreprises)", "Analyste Économique", "Consultant en Développement", "Responsable Planification"]
    },
    {
        "mention": "Droit et Techniques des Affaires",
        "code_filiere": "FIC",
        "nom_filiere": "Finances et Comptabilité",
        "description": "Objectif de former des spécialistes dans les différentes techniques quantitatives de la gestion financière, de la comptabilité analytique, de l'audit et du contrôle de gestion.",
        "bac_recommande": ["Bac C", "Bac D", "Bac G / STMG", "Bac OSE"],
        "matieres_cles": ["Comptabilité", "Mathématiques financières", "Fiscalité", "Gestion"],
        "profil_eleve": "Élève rigoureux, précis, à l'aise avec les chiffres, les comptes, les budgets et le contrôle financier.",
        "debouches": ["Comptable / Chef Comptable", "Auditeur Financier", "Contrôleur de Gestion", "Directeur Financier (CFO)"]
    },
    {
        "mention": "Droit et Techniques des Affaires",
        "code_filiere": "DTJA",
        "nom_filiere": "Droit et Techniques Juridiques des Affaires",
        "description": "Formation de juristes d'affaires maîtrisant les techniques juridiques nationales et internationales, enrichie par la maîtrise des outils informatiques.",
        "bac_recommande": ["Bac A", "Bac L", "Bac C", "Bac D", "Bac OSE"],
        "matieres_cles": ["Droit / Civisme", "Français", "Anglais", "Culture générale", "Rédaction"],
        "profil_eleve": "Élève doté d'un bon esprit d'analyse et de synthèse, aimant la rédaction, la réglementation, le droit commercial et la négociation.",
        "debouches": ["Juriste d'Entreprise", "Conseiller Juridique", "Spécialiste Contentieux & Contrats", "Consultant en Droit des Affaires"]
    },

    # 5. BIOTECHNOLOGIE ET AGRONOMIE
    {
        "mention": "Biotechnologie et Agronomie",
        "code_filiere": "IAA",
        "nom_filiere": "Industrie Agroalimentaire",
        "description": "Formation de cadres de qualité pour la transformation, la conservation, la sécurité sanitaire et la création de produits agroalimentaires.",
        "bac_recommande": ["Bac D", "Bac C", "Bac S"],
        "matieres_cles": ["SVT (Biologie)", "Chimie", "Physique", "Microbiologie"],
        "profil_eleve": "Élève passionné par la biologie, les sciences des aliments, la chimie appliquée et l'innovation agroalimentaire.",
        "debouches": ["Ingénieur Agroalimentaire", "Responsable Qualité & Sécurité Alimentaire", "Chef de Production Alimentaire", "Chercheur en R&D Alimentaire"]
    },
    {
        "mention": "Biotechnologie et Agronomie",
        "code_filiere": "AEE",
        "nom_filiere": "Agriculture et Élevage",
        "description": "Formation axée sur l'application des technologies modernes au monde rural, le développement agricole durable, la zootechnie et l'agri-business.",
        "bac_recommande": ["Bac D", "Bac C", "Bac S", "Bac Agricole"],
        "matieres_cles": ["SVT (Botanique & Zoologie)", "Écologie", "Chimie", "Gestion Agricole"],
        "profil_eleve": "Élève attaché au développement rural, à l'environnement, aux techniques agricoles modernes et à l'entreprenariat agricole.",
        "debouches": ["Ingénieur Agronome", "Conseiller Agricole", "Promoteur Agri-business", "Chef d'Exploitation Agricole/Élevage"]
    },
    {
        "mention": "Biotechnologie et Agronomie",
        "code_filiere": "PIP",
        "nom_filiere": "Pharmacologie et Industries Pharmaceutiques",
        "description": "Filière valorisant les propriétés thérapeutiques des plantes médicinales endémiques de Madagascar par une approche scientifique et la formulation pharmacologique.",
        "bac_recommande": ["Bac D", "Bac C", "Bac S"],
        "matieres_cles": ["Chimie Organique", "SVT / Biologie Végétale", "Biochimie", "Physique"],
        "profil_eleve": "Élève attiré par les sciences médicales, la chimie des médicaments, les plantes médicinales et la recherche pharmaceutique.",
        "debouches": ["Ingénieur Pharmacologue", "Responsable Labo Pharmaceutique", "Chercheur en Phyto-médicaments", "Contrôleur de Qualité Médicamenteuse"]
    },

    # 6. TOURISME
    {
        "mention": "Tourisme",
        "code_filiere": "TEE",
        "nom_filiere": "Tourisme et Environnement",
        "description": "Formation sensibilisant et enseignant la richesse de la biodiversité malagasy et de la culture pour former des professionnels de l'écotourisme et du développement durable.",
        "bac_recommande": ["Bac A", "Bac D", "Bac C", "Bac OSE"],
        "matieres_cles": ["SVT / Écologie", "Géographie / Histoire", "Français", "Anglais", "Communication"],
        "profil_eleve": "Élève passionné par la nature, la biodiversité, le développement durable, la découverte culturelle et la conservation.",
        "debouches": ["Guide Écotouristique", "Gestionnaire de Réserves / Parcs", "Chef de Projet Écotourisme", "Consultant Environnement & Tourisme"]
    },
    {
        "mention": "Tourisme",
        "code_filiere": "TEH",
        "nom_filiere": "Tourisme et Hôtellerie",
        "description": "Formation de professionnels capables de maîtriser l'organisation touristique, le management hôtelier, le guidage et l'art culinaire national et international.",
        "bac_recommande": ["Bac A", "Bac L", "Bac G", "Bac D", "Bac OSE"],
        "matieres_cles": ["Langues Vivantes (Anglais/Français/Autre)", "Communication", "Gestion Hôtelière", "Histoire/Géographie"],
        "profil_eleve": "Élève avec le sens de l'accueil, passionné par la restauration, la gestion d'hôtels, l'événementiel et les langues étrangères.",
        "debouches": ["Manager d'Hôtel / Resort", "Directeur de Restauration", "Organisateur d'Événements (MICE)", "Agent de Voyages / Tour Opérateur"]
    }
]

# Save JSON
json_path = "/home/zafinii/Documents/Project/Test/ispm_dataset.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# Save CSV
csv_path = "/home/zafinii/Documents/Project/Test/ispm_dataset.csv"
fields = ["mention", "code_filiere", "nom_filiere", "description", "bac_recommande", "matieres_cles", "profil_eleve", "debouches"]
with open(csv_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(fields)
    for item in data:
        writer.writerow([
            item["mention"],
            item["code_filiere"],
            item["nom_filiere"],
            item["description"],
            ", ".join(item["bac_recommande"]),
            ", ".join(item["matieres_cles"]),
            item["profil_eleve"],
            ", ".join(item["debouches"])
        ])

print("Datasets created successfully!")
