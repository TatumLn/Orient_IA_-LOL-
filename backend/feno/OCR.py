import json
import os
from google import genai
from google.genai import types
from PIL import Image

API_KEY = "eto ny API"
client = genai.Client(api_key=API_KEY)

nom_image = "bob.png"  # Fonctionne avec .webp, .png, .jpg, .jfif

# 1. Définition de la structure JSON attendue (Schéma Pydantic/Type)
schema_releve = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "est_un_releve_de_notes": types.Schema(
            type=types.Type.BOOLEAN,
            description="True si l'image est un relevé de notes (BAC, université, bulletin...), False sinon.",
        ),
        "erreur": types.Schema(
            type=types.Type.STRING,
            description="Message d'erreur si ce n'est pas un relevé de notes, sinon null ou vide.",
        ),
        "etablissement": types.Schema(
            type=types.Type.STRING,
            description="Nom de l'établissement, université ou école (null si absent).",
        ),
        "serie": types.Schema(
            type=types.Type.STRING,
            description="Série, filière ou parcours (null si absent).",
        ),
        "moyenne": types.Schema(
            type=types.Type.STRING,
            description="Moyenne générale obtenue (null si absente).",
        ),
        "mention": types.Schema(
            type=types.Type.STRING,
            description="Mention obtenue (null si absente).",
        ),
        "decision_jury": types.Schema(
            type=types.Type.STRING,
            description="Décision du jury ex: Admis, Ajourné (null si absente).",
        ),
        "notes": types.Schema(
            type=types.Type.ARRAY,
            description="Liste des matières et de leurs notes respectives.",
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

# 2. Traitement de l'image
if os.path.exists(nom_image):
    image = Image.open(nom_image).convert("RGB")

    prompt = """
    Analyse cette image :
    1. Vérifie si l'image est un relevé de notes ou bulletin scolaire (que ce soit un BAC, un diplôme universitaire, un bulletin trimestriel, etc.).
    2. Si l'image N'EST PAS un relevé de notes, définis `est_un_releve_de_notes` à false et indiques un message d'erreur clair dans le champ `erreur`.
    3. Si c'est un relevé de notes, extrais l'établissement, la série/filière, la moyenne, la mention, la décision du jury et la liste détaillée des notes.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, image],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema_releve,
        ),
    )

    # Affichage du résultat sous forme JSON structuré
    data = json.loads(response.text)
    print(json.dumps(data, indent=4, ensure_ascii=False))

else:
    print(f"Erreur : L'image '{nom_image}' est introuvable.")