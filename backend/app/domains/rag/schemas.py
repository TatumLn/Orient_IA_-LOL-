from typing import List, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    message: str = Field(..., description="Message de l'utilisateur")
    history: List[dict] = Field(default_factory=list, description="Historique de la conversation")


class ChatResponse(BaseModel):
    response: str = Field(..., description="Réponse de l'assistant")
    sources: List[str] = Field(default_factory=list, description="Filières/sources citées")
    tools_used: List[str] = Field(default_factory=list, description="Outils RAG appelés")


class FiliereChunk(BaseModel):
    id: str
    type: str = "filiere"
    titre: str
    mention: str
    domaine: str
    description: str
    niveaux: List[str] = Field(default_factory=list)
    diplomes: List[str] = Field(default_factory=list)
    series_bac_autorisees: List[str] = Field(default_factory=list)
    matieres_cles: List[str] = Field(default_factory=list)
    seuil_min: float = 10.0
    competences_developpees: List[str] = Field(default_factory=list)
    prerequis: List[str] = Field(default_factory=list)
    debouches_professionnels: List[str] = Field(default_factory=list)
    passerelles: List[str] = Field(default_factory=list)
    sources: List[str] = Field(default_factory=list)


class ToolResult(BaseModel):
    tool_name: str
    success: bool
    data: dict
