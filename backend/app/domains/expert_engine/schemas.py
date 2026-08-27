from typing import Dict, List, Optional
from pydantic import BaseModel, Field

class ProfilEtudiantInput(BaseModel):
    serie: str = Field(..., example="C", description="Série du Baccalauréat (A1, A2, C, D, L, OSE, S, TECHNIQUE)")
    note_malagasy: float = Field(10.0, ge=0, le=20)
    note_francais: float = Field(10.0, ge=0, le=20)
    note_anglais: float = Field(10.0, ge=0, le=20)
    note_hg: float = Field(10.0, ge=0, le=20)
    note_philo: float = Field(10.0, ge=0, le=20)
    note_maths: float = Field(10.0, ge=0, le=20)
    note_spc: float = Field(10.0, ge=0, le=20)
    note_svt: float = Field(10.0, ge=0, le=20)
    note_ses: Optional[float] = Field(10.0, ge=0, le=20)
    note_eps: float = Field(12.0, ge=0, le=20)

class FiliereEvaluationResult(BaseModel):
    code_filiere: str
    nom_filiere: str
    mention: str
    domaine: str
    probabilite: float
    justification: str

class OrientationEvaluationResponse(BaseModel):
    serie: str
    moyenne_ponderee: float
    filieres: List[FiliereEvaluationResult]
