import json
import io
from PIL import Image
from google import genai
from google.genai import types

from app.config import settings
from app.domains.ocr.schemas import ReleveNotesExtractionResult

class OCRService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not self.api_key:
                raise ValueError("GEMINI_API_KEY n'est pas définie dans les variables d'environnement.")
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def extract_from_image_bytes(self, image_bytes: bytes) -> ReleveNotesExtractionResult:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        schema_releve = types.Schema(
            type=types.Type.OBJECT,
            properties={
                "est_un_releve_de_notes": types.Schema(type=types.Type.BOOLEAN),
                "erreur": types.Schema(type=types.Type.STRING),
                "etablissement": types.Schema(type=types.Type.STRING),
                "serie": types.Schema(type=types.Type.STRING),
                "moyenne": types.Schema(type=types.Type.STRING),
                "mention": types.Schema(type=types.Type.STRING),
                "decision_jury": types.Schema(type=types.Type.STRING),
                "notes": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "matiere": types.Schema(type=types.Type.STRING),
                            "coefficient": types.Schema(type=types.Type.STRING),
                            "note": types.Schema(type=types.Type.STRING),
                            "note_max": types.Schema(type=types.Type.STRING),
                        },
                    ),
                ),
            },
            required=["est_un_releve_de_notes"],
        )

        prompt = """
        Analyse cette image :
        1. Vérifie si l'image est un relevé de notes ou bulletin scolaire (BAC, diplôme universitaire, bulletin trimestriel).
        2. Si ce N'EST PAS un relevé de notes, définis `est_un_releve_de_notes` à false et indique un message d'erreur clair dans `erreur`.
        3. Si c'est un relevé de notes, extrais l'établissement, la série/filière exacte (ex: A1, A2, C, D, L, OSE, S, TECHNIQUE), la moyenne, la mention, la décision du jury et la liste détaillée des notes.
        4. Pour chaque matière, précise la note obtenue et note_max (par exemple "20", "40", "60", "80").
        """


        response = self.client.models.generate_content(
            model="gemini-3.6-flash",
            contents=[prompt, image],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema_releve,
            ),
        )

        data = json.loads(response.text)
        return ReleveNotesExtractionResult(**data)
