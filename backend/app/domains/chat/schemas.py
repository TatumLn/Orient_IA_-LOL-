from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ChatMessageItem(BaseModel):
    role: str = Field(..., description="Rôle de l'émetteur : 'user' ou 'assistant' / 'bot'")
    content: str = Field(..., description="Contenu textuel du message")

class ChatRequest(BaseModel):
    message: str = Field(..., description="Message actuel envoyé par l'étudiant")
    history: Optional[List[ChatMessageItem]] = Field(default_factory=list, description="Historique de la conversation")
    student_context: Optional[Dict[str, Any]] = Field(default=None, description="Contexte optionnel de l'étudiant (notes, série, filières recommandées)")

class ChatResponse(BaseModel):
    response: str = Field(..., description="Réponse générée par le conseiller d'orientation OrientIA")
    detected_language: Optional[str] = Field(None, description="Langue détectée : 'malagasy' ou 'french'")
