import json
from google import genai
from google.genai import types
from app.config import settings
from app.domains.rag.retriever import (
    rechercher_formations,
    verifier_prerequis,
    comparer_parcours,
    rechercher_competences,
    identifier_debouches,
    expliquer_recommandation,
)
from app.domains.rag.schemas import ChatMessage, ChatResponse


TOOLS_MAP = {
    "rechercher_formation": lambda **kw: rechercher_formations(kw.get("query", "")),
    "verifier_prerequis": lambda **kw: verifier_prerequis(kw.get("code_filiere", ""), kw.get("serie_bac", "")),
    "comparer_parcours": lambda **kw: comparer_parcours(kw.get("codes", [])),
    "rechercher_competences": lambda **kw: rechercher_competences(kw.get("domaine_ou_metier", "")),
    "identifier_debouches": lambda **kw: identifier_debouches(kw.get("code_filiere", "")),
    "expliquer_recommandation": lambda **kw: expliquer_recommandation(kw.get("profil_notes", {}), kw.get("code_filiere", "")),
}

TOOL_DECLARATIONS = [
    types.FunctionDeclaration(
        name="rechercher_formation",
        description="Recherche les filières ISPM correspondant à une requête (domaine, métier, centre d'intérêt).",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "query": types.Schema(type=types.Type.STRING, description="Requête (ex: 'informatique', 'data scientist')"),
            },
            required=["query"],
        ),
    ),
    types.FunctionDeclaration(
        name="verifier_prerequis",
        description="Vérifie si une série BAC est éligible pour une filière donnée.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "code_filiere": types.Schema(type=types.Type.STRING, description="Code de la filière (ex: IGGLIA, GCA, FIC)"),
                "serie_bac": types.Schema(type=types.Type.STRING, description="Série du BAC (ex: C, D, S, A1, L)"),
            },
            required=["code_filiere", "serie_bac"],
        ),
    ),
    types.FunctionDeclaration(
        name="comparer_parcours",
        description="Compare plusieurs filières ISPM côte à côte (compétences, débouchés, seuils).",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "codes": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(type=types.Type.STRING),
                    description="Codes de filières à comparer (ex: ['IGGLIA', 'ESIIA'])",
                ),
            },
            required=["codes"],
        ),
    ),
    types.FunctionDeclaration(
        name="rechercher_competences",
        description="Trouve les filières liées à un domaine, une compétence ou un métier donné.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "domaine_ou_metier": types.Schema(type=types.Type.STRING, description="Domaine ou métier (ex: 'informatique', 'comptabilité')"),
            },
            required=["domaine_ou_metier"],
        ),
    ),
    types.FunctionDeclaration(
        name="identifier_debouches",
        description="Retourne les débouchés professionnels d'une filière ISPM.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "code_filiere": types.Schema(type=types.Type.STRING, description="Code de la filière (ex: IGGLIA, PIP, TEH)"),
            },
            required=["code_filiere"],
        ),
    ),
    types.FunctionDeclaration(
        name="expliquer_recommandation",
        description="Explique pourquoi une filière est recommandée pour un profil étudiant donné.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "code_filiere": types.Schema(type=types.Type.STRING, description="Code de la filière recommandée"),
                "profil_notes": types.Schema(
                    type=types.Type.OBJECT,
                    description="Profil étudiant avec notes (serie, note_maths, note_spc, etc.)",
                ),
            },
            required=["code_filiere", "profil_notes"],
        ),
    ),
]

SYSTEM_PROMPT = """Tu es ORIENT'IA, un assistant d'orientation académique intelligent pour l'ISPM (Institut Supérieur Polytechnique de Madagascar).

Ton rôle est d'aider les lycéens et étudiants à :
- Découvrir les filières de l'ISPM
- Vérifier leur éligibilité selon leur série BAC
- Comparer des parcours
- Comprendre les compétences et débouchés de chaque filière
- Recevoir des recommandations personnalisées

Règles importantes :
1. Utilise les outils disponibles pour chercher les informations avant de répondre.
2. Ne jamais inventer de formation ou de règle d'admission.
3. Cite tes sources (quand tu utilises un outil, mentionne-le).
4. Si une information manque, oriente vers l'administration ISPM.
5. Sois clair, concis et bienveillant.
6. Tu peux appeler plusieurs outils en séquence si nécessaire.
7. Si un profil étudiant t'est donné (notes, série), utilise l'outil expliquer_recommandation pour argumenter ta réponse.
"""


class OrchestratorRAG:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not self.api_key:
                raise ValueError("GEMINI_API_KEY n'est pas définie.")
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def _execute_tool(self, name: str, args: dict) -> dict:
        if name not in TOOLS_MAP:
            return {"error": f"Outil inconnu: {name}"}
        try:
            return TOOLS_MAP[name](**args)
        except Exception as e:
            return {"error": str(e)}

    def _collect_sources(self, result: dict, sources: list):
        if "formations" in result:
            for f in result["formations"]:
                code = f.get("code", "")
                if code and code not in sources:
                    sources.append(code)
        if "code_filiere" in result and result["code_filiere"] not in sources:
            sources.append(result["code_filiere"])
        if "comparaison" in result:
            for c in result["comparaison"]:
                code = c.get("code", "")
                if code and code not in sources:
                    sources.append(code)

    def process(self, msg: ChatMessage) -> ChatResponse:
        tools_used = []
        sources = []

        try:
            contents = []

            # Ajouter l'historique
            for h in msg.history:
                role = "user" if h.get("role") == "user" else "model"
                contents.append(types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=h.get("text", ""))],
                ))

            # Message utilisateur
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text=msg.message)],
            ))

            # Appel 1 : LLM décide quels outils appeler (sans AFC)
            response = self.client.models.generate_content(
                model="gemini-3.6-flash",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    tools=[types.Tool(function_declarations=TOOL_DECLARATIONS)],
                ),
            )

            if not response.candidates:
                return ChatResponse(response="Désolé, je n'ai pas pu générer de réponse.", sources=[], tools_used=[])

            candidate = response.candidates[0]
            if not candidate.content or not candidate.content.parts:
                return ChatResponse(response="Désolé, une erreur est survenue.", sources=[], tools_used=[])

            function_calls = [p.function_call for p in candidate.content.parts if p.function_call]

            if function_calls:
                # Exécuter les outils manuellement
                tool_response_parts = []
                for fc in function_calls:
                    tool_name = fc.name
                    tool_args = dict(fc.args) if fc.args else {}
                    tools_used.append(tool_name)

                    result = self._execute_tool(tool_name, tool_args)
                    self._collect_sources(result, sources)

                    tool_response_parts.append(types.Part.from_function_response(
                        name=tool_name,
                        response=result,
                    ))

                # Ajouter la réponse du modèle (avec function calls) dans l'historique
                contents.append(candidate.content)

                # Ajouter la réponse des outils
                contents.append(types.Content(
                    role="user",
                    parts=tool_response_parts,
                ))

                # Appel 2 : LLM formule la réponse finale
                final_response = self.client.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                    ),
                )

                response_text = ""
                if final_response.candidates:
                    for part in final_response.candidates[0].content.parts:
                        if part.text:
                            response_text += part.text

                return ChatResponse(response=response_text or "Voici les résultats de ma recherche.", sources=sources, tools_used=tools_used)

            # Pas de function call - réponse directe
            text_parts = [p.text for p in candidate.content.parts if p.text]
            response_text = "\n".join(text_parts) if text_parts else "Je n'ai pas de réponse pour cette question."
            return ChatResponse(response=response_text, sources=sources, tools_used=tools_used)

        except Exception as e:
            raise Exception(f"Erreur orchestrateur: {str(e)}")


orchestrator = OrchestratorRAG()
