from typing import List, Optional
from pydantic import BaseModel, Field

class MatiereNoteItem(BaseModel):
    matiere: Optional[str] = Field(None, description="Nom de la matière")
    coefficient: Optional[str] = Field(None, description="Coefficient de la matière")
    note: Optional[str] = Field(None, description="Note obtenue")
    note_max: Optional[str] = Field(None, description="Barème / Note maximale")

class ReleveNotesExtractionResult(BaseModel):
    est_un_releve_de_notes: bool = Field(..., description="True si l'image est un relevé de notes, False sinon.")
    erreur: Optional[str] = Field(None, description="Message d'erreur si ce n'est pas un relevé de notes.")
    etablissement: Optional[str] = Field(None, description="Nom de l'établissement")
    serie: Optional[str] = Field(None, description="Série ou filière (ex: C, D, S, A1, A2, L, OSE)")
    moyenne: Optional[str] = Field(None, description="Moyenne générale")
    mention: Optional[str] = Field(None, description="Mention obtenue")
    decision_jury: Optional[str] = Field(None, description="Décision du jury (Admis, Ajourné...)")
    notes: List[MatiereNoteItem] = Field(default_factory=list, description="Liste des matières et de leurs notes")
