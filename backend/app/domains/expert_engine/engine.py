from typing import Dict, List, Tuple
from app.domains.expert_engine.coefficients import COEFFICIENTS_SERIES
from app.domains.expert_engine.filieres import FILIERES_ISPM
from app.domains.expert_engine.schemas import ProfilEtudiantInput, FiliereEvaluationResult, OrientationEvaluationResponse

class MoteurOrientationExpertISPM:
    """
    Système Expert d'Orientation ISPM basé sur la grille officielle des coefficients par série,
    les filtres d'éligibilité stricts, et le calcul de probabilités par filière.
    """

    def calculer_moyenne_ponderee(self, profil: ProfilEtudiantInput) -> float:
        serie = profil.serie.upper().strip()
        coeffs = COEFFICIENTS_SERIES.get(serie, {})
        if not coeffs:
            return 10.0

        mapping_notes = {
            "malagasy": profil.note_malagasy,
            "francais": profil.note_francais,
            "anglais": profil.note_anglais,
            "hg": profil.note_hg,
            "philo": profil.note_philo,
            "maths": profil.note_maths,
            "spc": profil.note_spc,
            "svt": profil.note_svt,
            "ses": profil.note_ses if profil.note_ses is not None else 10.0,
            "eps": profil.note_eps,
        }

        total_points = 0.0
        total_coeffs = 0

        for matiere, coeff in coeffs.items():
            if coeff > 0 and matiere in mapping_notes:
                total_points += mapping_notes[matiere] * coeff
                total_coeffs += coeff

        return round(total_points / total_coeffs, 2) if total_coeffs > 0 else 10.0

    def evaluer_toutes_les_filieres(self, profil: ProfilEtudiantInput) -> OrientationEvaluationResponse:
        serie = profil.serie.upper().strip()
        est_scientifique = serie in ['C', 'S', 'D', 'OSE', 'TECHNIQUE']
        moyenne_ponderee = self.calculer_moyenne_ponderee(profil)

        mapping_notes = {
            "maths": profil.note_maths,
            "spc": profil.note_spc,
            "svt": profil.note_svt,
            "francais": profil.note_francais,
            "anglais": profil.note_anglais,
            "ses": profil.note_ses if profil.note_ses is not None else 10.0,
            "hg": profil.note_hg,
            "philo": profil.note_philo,
        }

        evaluations: List[FiliereEvaluationResult] = []

        for code, info in FILIERES_ISPM.items():
            series_autorisees = [s.upper() for s in info['series_autorisees']]

            if not est_scientifique and serie not in series_autorisees:
                continue

            moy_svt = profil.note_svt
            moy_maths = profil.note_maths
            if serie in ['D', 'S'] and moy_svt >= 14.0 and moy_maths < 9.5 and code in ['IAA', 'PIP', 'AEE']:
                probabilite = min(95.0, (moy_svt / 20.0) * 100.0)
                evaluations.append(
                    FiliereEvaluationResult(
                        code_filiere=code,
                        nom_filiere=info["nom_filiere"],
                        mention=info["mention"],
                        domaine=info["domaine"],
                        probabilite=round(probabilite, 1),
                        justification=f"💡 Réorientation experte : Excellente note SVT ({moy_svt}/20) pour profil {serie}."
                    )
                )
                continue

            matieres_cles = info['matieres_cles']
            notes_cles = [mapping_notes[m] for m in matieres_cles if m in mapping_notes]
            moyenne_cles = sum(notes_cles) / len(notes_cles) if notes_cles else moyenne_ponderee

            score_global = (moyenne_ponderee * 0.4) + (moyenne_cles * 0.6)
            seuil = info['seuil_min']

            if score_global < seuil:
                probabilite = max(10.0, (score_global / seuil) * 50.0)
                justification = f"⚠️ Score global ({score_global:.2f}/20) légèrement sous le seuil requis ({seuil}/20)."
            else:
                probabilite = min(98.0, 50.0 + ((score_global - seuil) / (20.0 - seuil)) * 48.0)
                justification = f"✅ Adéquation validée (Moy. pondérée: {moyenne_ponderee:.2f}, Score clés: {moyenne_cles:.2f})."

            evaluations.append(
                FiliereEvaluationResult(
                    code_filiere=code,
                    nom_filiere=info["nom_filiere"],
                    mention=info["mention"],
                    domaine=info["domaine"],
                    probabilite=round(probabilite, 1),
                    justification=justification
                )
            )

        evaluations.sort(key=lambda x: x.probabilite, reverse=True)

        return OrientationEvaluationResponse(
            serie=serie,
            moyenne_ponderee=moyenne_ponderee,
            filieres=evaluations
        )
