from fastapi import APIRouter, UploadFile, File, HTTPException
from app.domains.ocr.service import OCRService
from app.domains.ocr.schemas import ReleveNotesExtractionResult

router = APIRouter()
ocr_service = OCRService()

@router.post("/scan", response_model=ReleveNotesExtractionResult)
async def scan_releve_notes(file: UploadFile = File(...)):
    """
    Scanne une image de bulletin / relevé de notes BAC et extrait automatiquement les notes.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier fourni doit être une image.")

    try:
        contents = await file.read()
        res = ocr_service.extract_from_image_bytes(contents)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur d'extraction OCR : {str(e)}")
