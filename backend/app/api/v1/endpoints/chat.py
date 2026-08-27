from fastapi import APIRouter, HTTPException
from app.domains.chat.schemas import ChatRequest, ChatResponse
from app.domains.chat.service import ChatService

router = APIRouter()
chat_service = ChatService()

@router.post("/message", response_model=ChatResponse)
async def send_chat_message(request: ChatRequest):
    """
    Reçoit un message de l'étudiant, consulte le modèle Gemini 2.5 Flash avec le contexte ISPM,
    et renvoie une réponse pédagogique, sobre et professionnelle en Malagasy ou en Français.
    """
    try:
        response = chat_service.generate_response(
            message=request.message,
            history=request.history,
            student_context=request.student_context
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur du service de chat : {str(e)}")
