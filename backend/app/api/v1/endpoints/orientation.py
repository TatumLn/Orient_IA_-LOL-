from fastapi import APIRouter, HTTPException
from app.domains.expert_engine.schemas import ProfilEtudiantInput, OrientationEvaluationResponse
from app.domains.expert_engine.engine import MoteurOrientationExpertISPM

router = APIRouter()
moteur_expert = MoteurOrientationExpertISPM()

@router.post("/evaluate", response_model=OrientationEvaluationResponse)
def evaluate_orientation(profil: ProfilEtudiantInput):
    """
    Évalue les filières ISPM éligibles et calcule le pourcentage d'adéquation pour un étudiant.
    """
    try:
        res = moteur_expert.evaluer_toutes_les_filieres(profil)
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
