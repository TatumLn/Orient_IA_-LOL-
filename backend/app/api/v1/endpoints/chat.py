from fastapi import APIRouter, HTTPException
from app.domains.rag.schemas import ChatMessage, ChatResponse
from app.domains.rag.orchestrator import orchestrator
from app.domains.rag.vectorstore import vector_store
import traceback

router = APIRouter()


@router.on_event("startup")
async def index_corpus():
    try:
        count = vector_store.index_corpus()
        if count > 0:
            print(f"[RAG] {count} nouvelles filières indexées dans ChromaDB.")
        else:
            print(f"[RAG] Corpus déjà indexé ({vector_store.count()} documents).")
    except Exception as e:
        print(f"[RAG] Erreur d'indexation : {e}")
        traceback.print_exc()


@router.post("/message", response_model=ChatResponse)
async def send_message(msg: ChatMessage):
    """
    Envoie un message à l'assistant ORIENT'IA et retourne une réponse basée sur le RAG.
    """
    try:
        response = orchestrator.process(msg)
        return response
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erreur de l'assistant : {str(e)}")


@router.get("/corpus/status")
async def corpus_status():
    """Retourne le statut du corpus RAG."""
    return {
        "total_chunks": vector_store.count(),
        "status": "ok" if vector_store.count() > 0 else "empty",
    }
