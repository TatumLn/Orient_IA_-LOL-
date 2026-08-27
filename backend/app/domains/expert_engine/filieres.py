"""
Référentiel des filières ISPM, mentions et critères d'admission.
"""

FILIERES_ISPM = {
    "IGGLIA": {
        "mention": "Informatique et Télécommunications",
        "nom_filiere": "Informatique de Gestion, Génie Logiciel et IA",
        "series_autorisees": ["C", "S", "D", "OSE", "TECHNIQUE"],
        "matieres_cles": ["maths", "francais"],
        "seuil_min": 11.0, "domaine": "Technique"
    },
    "ESIIA": {
        "mention": "Informatique et Télécommunications",
        "nom_filiere": "Électronique, Système Informatique et IA",
        "series_autorisees": ["C", "S", "TECHNIQUE"],
        "matieres_cles": ["spc", "maths"],
        "seuil_min": 11.0, "domaine": "Technique"
    },
    "IMTICIA": {
        "mention": "Informatique et Télécommunications",
        "nom_filiere": "Informatique Multimédia, TIC et IA",
        "series_autorisees": ["C", "D", "S", "OSE", "TECHNIQUE"],
        "matieres_cles": ["maths", "francais"],
        "seuil_min": 10.5, "domaine": "Technique / Multimédia"
    },
    "ISAIA": {
        "mention": "Informatique et Télécommunications",
        "nom_filiere": "Informatique, Statistique Appliquée et IA",
        "series_autorisees": ["C", "D", "S", "OSE"],
        "matieres_cles": ["maths", "spc"],
        "seuil_min": 12.0, "domaine": "Technique / Data Science"
    },
    "EMII": {
        "mention": "Génie Industriel",
        "nom_filiere": "Électro-Mécanique et Informatique Industrielle",
        "series_autorisees": ["C", "S", "TECHNIQUE"],
        "matieres_cles": ["spc", "maths"],
        "seuil_min": 11.0, "domaine": "Industriel"
    },
    "ICMP": {
        "mention": "Génie Industriel",
        "nom_filiere": "Industries Chimiques, Minières et Pétrolières",
        "series_autorisees": ["C", "D", "S"],
        "matieres_cles": ["spc", "maths"],
        "seuil_min": 11.5, "domaine": "Industriel / Chimie"
    },
    "GCA": {
        "mention": "Génie Civil et Architecture",
        "nom_filiere": "Génie Civil et Architecture",
        "series_autorisees": ["C", "D", "S", "TECHNIQUE"],
        "matieres_cles": ["maths", "spc"],
        "seuil_min": 11.0, "domaine": "Technique / Construction"
    },
    "CAA": {
        "mention": "Droit et Techniques des Affaires",
        "nom_filiere": "Commerce et Administration des Affaires",
        "series_autorisees": ["A1", "A2", "L", "C", "D", "G", "OSE"],
        "matieres_cles": ["ses", "francais", "anglais"],
        "seuil_min": 10.0, "domaine": "Tertiaire"
    },
    "EMP": {
        "mention": "Droit et Techniques des Affaires",
        "nom_filiere": "Économie et Management de Projet",
        "series_autorisees": ["C", "D", "A1", "A2", "L", "OSE", "G"],
        "matieres_cles": ["ses", "maths"],
        "seuil_min": 10.5, "domaine": "Tertiaire"
    },
    "FIC": {
        "mention": "Droit et Techniques des Affaires",
        "nom_filiere": "Finances et Comptabilité",
        "series_autorisees": ["C", "D", "G", "OSE", "A1", "A2", "L"],
        "matieres_cles": ["maths", "ses"],
        "seuil_min": 10.0, "domaine": "Tertiaire"
    },
    "DTJA": {
        "mention": "Droit et Techniques des Affaires",
        "nom_filiere": "Droit et Techniques Juridiques des Affaires",
        "series_autorisees": ["A1", "A2", "L", "C", "D", "OSE"],
        "matieres_cles": ["francais", "philo", "hg"],
        "seuil_min": 10.0, "domaine": "Tertiaire / Droit"
    },
    "IAA": {
        "mention": "Biotechnologie et Agronomie",
        "nom_filiere": "Industrie Agroalimentaire",
        "series_autorisees": ["D", "C", "S"],
        "matieres_cles": ["svt", "spc"],
        "seuil_min": 11.0, "domaine": "Biologie"
    },
    "AEE": {
        "mention": "Biotechnologie et Agronomie",
        "nom_filiere": "Agriculture et Élevage",
        "series_autorisees": ["D", "C", "S"],
        "matieres_cles": ["svt", "spc"],
        "seuil_min": 10.5, "domaine": "Biologie / Agri-business"
    },
    "PIP": {
        "mention": "Biotechnologie et Agronomie",
        "nom_filiere": "Pharmacologie et Industries Pharmaceutiques",
        "series_autorisees": ["D", "C", "S"],
        "matieres_cles": ["spc", "svt"],
        "seuil_min": 12.0, "domaine": "Biologie / Pharmacie"
    },
    "TEE": {
        "mention": "Tourisme",
        "nom_filiere": "Tourisme et Environnement",
        "series_autorisees": ["A1", "A2", "L", "D", "C", "OSE"],
        "matieres_cles": ["svt", "francais", "anglais"],
        "seuil_min": 10.0, "domaine": "Tourisme / Environnement"
    },
    "TEH": {
        "mention": "Tourisme",
        "nom_filiere": "Tourisme et Hôtellerie",
        "series_autorisees": ["A1", "A2", "L", "G", "D", "OSE"],
        "matieres_cles": ["francais", "anglais", "hg"],
        "seuil_min": 10.0, "domaine": "Tourisme / Hôtellerie"
    }
}
