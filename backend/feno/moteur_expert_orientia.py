import os
import pandas as pd
import numpy as np

class MoteurOrientationExpertISPM:
    """
    Système Expert d'Orientation ISPM basé sur la grille officielle des coefficients par série,
    les filtres d'éligibilité stricts, et le calcul de probabilités par filière.
    """

    # Grille officielle des coefficients par série
    COEFFICIENTS_SERIES = {
        "A1": {"malagasy": 4, "francais": 3, "anglais": 2, "hg": 4, "philo": 4, "maths": 1, "spc": 1, "svt": 1, "ses": 0, "eps": 1},
        "A2": {"malagasy": 4, "francais": 2, "anglais": 1, "hg": 4, "philo": 4, "maths": 3, "spc": 2, "svt": 2, "ses": 0, "eps": 1},
        "C":  {"malagasy": 3, "francais": 2, "anglais": 1, "hg": 2, "philo": 2, "maths": 5, "spc": 5, "svt": 2, "ses": 2, "eps": 1},
        "D":  {"malagasy": 3, "francais": 2, "anglais": 1, "hg": 2, "philo": 2, "maths": 4, "spc": 4, "svt": 4, "ses": 2, "eps": 1},
        "L":  {"malagasy": 6, "francais": 5, "anglais": 5, "hg": 4, "philo": 5, "maths": 1, "spc": 1, "svt": 1, "ses": 1, "eps": 2},
        "OSE": {"malagasy": 3, "francais": 3, "anglais": 2, "hg": 6, "philo": 3, "maths": 5, "spc": 1, "svt": 1, "ses": 6, "eps": 2},
        "S":  {"malagasy": 3, "francais": 2, "anglais": 2, "hg": 2, "philo": 2, "maths": 6, "spc": 6, "svt": 6, "ses": 0, "eps": 2}
    }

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
            "series_autorisees": ["C", "D", "S", "OSE", "TECHNIQUE"], # A2, A1, L exclus à juste titre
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

    def calculer_moyenne_ponderee(self, profil, serie):
        """ Calcule la moyenne officielle pondérée selon les coefficients de la série. """
        coeffs = self.COEFFICIENTS_SERIES.get(serie, {})
        if not coeffs:
            return float(profil.get('moyenne_generale', 10))

        total_points = 0
        total_coeffs = 0

        mapping_notes = {
            "malagasy": float(profil.get('note_malagasy', 10)),
            "francais": float(profil.get('note_francais', 10)),
            "anglais": float(profil.get('note_anglais', 10)),
            "hg": float(profil.get('note_hg', 10)),
            "philo": float(profil.get('note_philo', 10)),
            "maths": float(profil.get('note_maths', 10)),
            "spc": float(profil.get('note_spc', 10)),
            "svt": float(profil.get('note_svt', 10)),
            "ses": float(profil.get('note_ses', 10) if pd.notna(profil.get('note_ses')) else 10),
            "eps": float(profil.get('note_eps', 12))
        }

        for matiere, coeff in coeffs.items():
            if coeff > 0 and matiere in mapping_notes:
                total_points += mapping_notes[matiere] * coeff
                total_coeffs += coeff

        return total_points / total_coeffs if total_coeffs > 0 else 10.0

    def evaluer_toutes_les_filieres(self, profil):
        """
        Évalue toutes les filières éligibles et calcule un score de probabilité (%) 
        basé sur la moyenne pondérée et les matières clés.
        """
        serie = str(profil.get('serie', '')).upper().strip()
        est_scientifique = serie in ['C', 'S', 'D', 'OSE', 'TECHNIQUE']
        
        moyenne_ponderee = self.calculer_moyenne_ponderee(profil, serie)
        resultats = {}

        for code, info in self.FILIERES_ISPM.items():
            series_autorisees = [s.upper() for s in info['series_autorisees']]

            # Filtrage strict des séries non autorisées
            if not est_scientifique and serie not in series_autorisees:
                continue

            # Cas particulier : Réorientation SVT (Série D/S vers Bio-industrie)
            moy_svt = float(profil.get('note_svt', 10))
            moy_maths = float(profil.get('note_maths', 10))
            if serie in ['D', 'S'] and moy_svt >= 14.0 and moy_maths < 9.5 and code in ['IAA', 'PIP', 'AEE']:
                probabilite = min(95.0, (moy_svt / 20) * 100)
                resultats[code] = {
                    "probabilite": probabilite,
                    "justification": f"💡 Réorientation experte : Excellente SVT ({moy_svt}) pour profil {serie}."
                }
                continue

            # Évaluation des matières clés spécifiques à la filière
            matieres_cles = info['matieres_cles']
            notes_cles = []
            mapping_notes = {
                "maths": float(profil.get('note_maths', 10)),
                "spc": float(profil.get('note_spc', 10)),
                "svt": float(profil.get('note_svt', 10)),
                "francais": float(profil.get('note_francais', 10)),
                "anglais": float(profil.get('note_anglais', 10)),
                "ses": float(profil.get('note_ses', 10) if pd.notna(profil.get('note_ses')) else 10),
                "hg": float(profil.get('note_hg', 10)),
                "philo": float(profil.get('note_philo', 10))
            }

            for m in matieres_cles:
                if m in mapping_notes:
                    notes_cles.append(mapping_notes[m])

            moyenne_cles = sum(notes_cles) / len(notes_cles) if notes_cles else moyenne_ponderee

            # Calcul du score combiné (Moyenne pondérée générale + Matières clés)
            score_global = (moyenne_ponderee * 0.4) + (moyenne_cles * 0.6)

            # Application du seuil minimum requis par l'ISPM
            seuil = info['seuil_min']
            if score_global < seuil:
                # Probabilité réduite si en dessous du seuil
                probabilite = max(10.0, (score_global / seuil) * 50.0)
                justification = f"⚠️ Score global ({score_global:.2f}/20) légèrement sous le seuil de la filière ({seuil})."
            else:
                # Probabilité proportionnelle au dépassement du seuil
                probabilite = min(98.0, 50.0 + ((score_global - seuil) / (20 - seuil)) * 48.0)
                justification = f"✅ Adéquation validée (Moy. pondérée: {moyenne_ponderee:.2f}, Score clés: {moyenne_cles:.2f})."

            resultats[code] = {
                "probabilite": round(probabilite, 1),
                "justification": justification
            }

        return moyenne_ponderee, resultats


# ==========================================
# INTERFACE INTERACTIVE DE TEST AVEC COEFFICIENTS
# ==========================================
def simuler_orientation():
    print("\n" + "="*70)
    print("   SIMULATEUR D'ORIENTATION ISPM (BASÉ SUR LES COEFFICIENTS OFFICIELS)")
    print("="*70)

    try:
        serie = input("Entrez votre série de Bac (A1, A2, C, D, L, OSE, S) : ").strip().upper()
        if serie not in MoteurOrientationExpertISPM.COEFFICIENTS_SERIES:
            print("❌ Série non reconnue dans la grille officielle.")
            return

        print(f"\nSaisie des notes (sur 20) pour la Série {serie} :")
        profil = {
            'serie': serie,
            'note_malagasy': float(input(" • Malagasy : ") or "10"),
            'note_francais': float(input(" • Français : ") or "10"),
            'note_anglais': float(input(" • Anglais / LV2 : ") or "10"),
            'note_hg': float(input(" • Histoire-Géographie : ") or "10"),
            'note_philo': float(input(" • Philosophie : ") or "10"),
            'note_maths': float(input(" • Mathématiques : ") or "10"),
            'note_spc': float(input(" • Physique-Chimie (SPC) : ") or "10"),
            'note_svt': float(input(" • SVT : ") or "10"),
            'note_ses': float(input(" • SES (laisser vide si non concerné) : ") or "10"),
        }

        moteur = MoteurOrientationExpertISPM()
        moyenne_ponderee, resultats = moteur.evaluer_toutes_les_filieres(profil)

        print("\n" + "="*70)
        print(f" 📊 RÉSULTATS DE L'ORIENTATION (Moyenne Pondérée Officielle : {moyenne_ponderee:.2f}/20)")
        print("="*70)

        if not resultats:
            print("❌ Aucune filière éligible pour cette série avec ces notes.")
        else:
            # Trier les filières par probabilité décroissante
            filieres_triees = sorted(resultats.items(), key=lambda x: x[1]['probabilite'], reverse=True)

            for code, data in filieres_triees:
                infos = moteur.FILIERES_ISPM[code]
                barre = "█" * int(data['probabilite'] // 5) + "-" * (20 - int(data['probabilite'] // 5))
                print(f"\n🎯 **{code}** - {infos['nom_filiere']}")
                print(f"   • Mention     : {infos['mention']}")
                print(f"   • Probabilité : [{barre}] {data['probabilite']}%")
                print(f"   • Analyse     : {data['justification']}")
                print("-" * 70)

    except ValueError:
        print("\n❌ Erreur : Veuillez saisir des nombres valides pour les notes.")

if __name__ == "__main__":
    simuler_orientation()