from fastapi import APIRouter
from app.api.v1.endpoints import orientation, ocr

api_router = APIRouter()
api_router.include_router(orientation.router, prefix="/orientation", tags=["Orientation"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
