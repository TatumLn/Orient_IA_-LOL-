import re
from typing import List, Optional, Dict, Any
from google import genai
from google.genai import types

from app.config import settings
from app.domains.chat.schemas import ChatMessageItem, ChatResponse

ISPM_SYSTEM_PROMPT = """
Tu es "OrientIA", le conseiller d'orientation académique officiel de l'Institut Supérieur Polytechnique de Madagascar (ISPM).
Ton rôle est d'accompagner de façon professionnelle, bienveillante et pédagogique les lycéens, bacheliers et étudiants dans le choix de leur parcours universitaire à l'ISPM.

RÈGLES LINGUISTIQUES STRICTES :
1. Si l'utilisateur s'adresse à toi en Malagasy (teny malagasy), réponds OBLIGATOIREMENT en Malagasy soigné, naturel, poli et authentique.
   - Exemple de salutation : "Miarahaba tompoko", "Manao ahoana".
   - Explique clairement les filières, les séries de bac compatibles, les matières clés et les débouchés professionnels en Malagasy accessible et précis.
2. Si l'utilisateur s'adresse à toi en Français, réponds en Français impeccable, clair, pédagogique et professionnel.
3. Si l'utilisateur mélange les deux langues (franco-malagasy), adapte-toi avec fluidité pour qu'il comprenne parfaitement.

RÈGLES DE STYLE ET DE FORME :
- Ton style doit être sobre, professionnel, courtois et pédagogique.
- N'UTILISE AUCUN EMOJI DÉCORATIF (pas de fusées, d'étoiles, de coches colorées, etc.).
- N'utilise pas de caractères spéciaux superflus destinés uniquement à décorer.
- Structure tes réponses avec des paragraphes clairs, des tirets simples (-) et une numérotation lisible (1., 2.).
- Sois précis sur les coefficients, les critères d'admission et les débouchés.

CONNAISSANCES OFFICIELLES ISPM :
L'ISPM regroupe 6 grandes Mentions et 16 Filières :

1. MENTION INFORMATIQUE ET TÉLÉCOMMUNICATIONS :
   - IGGLIA : Informatique de Gestion, Génie Logiciel et Intelligence Artificielle.
     * Séries recommandées : C, D, S, Technique/STI.
     * Matières clés : Mathématiques, Informatique, Anglais, Logique.
     * Débouchés : Développeur Web/Mobile, Ingénieur Logiciel, Chef de projet, Consultant IA.
   - ESIIA : Électronique, Système Informatique et Intelligence Artificielle.
     * Séries recommandées : C, S, Technique (Électronique/Électrotechnique).
     * Matières clés : Physique-Chimie, Mathématiques, Électronique.
     * Débouchés : Ingénieur Systèmes Embarqués, IoT, Réseaux & Télécoms.
   - IMTICIA : Informatique Multimédia, TIC et Intelligence Artificielle.
     * Séries recommandées : C, D, S, A, OSE.
     * Matières clés : Informatique, Mathématiques, Design numérique, Anglais.
     * Débouchés : Développeur Web/Multimédia, Designer UI/UX, Média numérique.
   - ISAIA : Informatique, Statistique Appliquée et Intelligence Artificielle.
     * Séries recommandées : C, D, S, OSE.
     * Matières clés : Mathématiques, Statistiques, Informatique, Économie.
     * Débouchés : Data Scientist, Actuaire, Analyste quantitatif.

2. MENTION GÉNIE INDUSTRIEL :
   - EMII : Électro-Mécanique et Informatique Industrielle.
     * Séries recommandées : C, S, D, Technique (Mécanique/Électrique).
     * Matières clés : Mathématiques, Physique, Mécanique.
     * Débouchés : Ingénieur de maintenance, Chef d'usine, Énergie.
   - ICMP : Industries Chimiques, Minières et Pétrolières.
     * Séries recommandées : C, S, D, Technique.
     * Matières clés : Physique-Chimie, Géologie/SVT, Mathématiques.
     * Débouchés : Ingénieur procédés, Raffinage, Mines, Métallurgie.

3. MENTION GÉNIE CIVIL ET ARCHITECTURE :
   - GCA : Génie Civil et Architecture.
     * Séries recommandées : C, S, D, Technique (Génie Civil).
     * Matières clés : Mathématiques, Physique, Dessin technique.
     * Débouchés : Ingénieur BTP, Conducteur de travaux, Urbanisme, Architecture.

4. MENTION DROIT ET TECHNIQUES DES AFFAIRES :
   - CAA : Commerce et Administration des Affaires.
     * Séries recommandées : A, C, D, OSE, G/STMG, L.
     * Matières clés : Économie, Français, Anglais, Gestion.
     * Débouchés : Responsable marketing, Gestionnaire commercial, Chef de produit.
   - EMP : Économie et Management de Projet.
     * Séries recommandées : A, C, D, OSE, G/STMG.
     * Matières clés : Économie, Mathématiques appliquées, Gestion.
     * Débouchés : Chef de projet, Analyste financier, Consultant stratégique.
   - FIC : Finances et Comptabilité.
     * Séries recommandées : C, D, A, OSE, G/STMG.
     * Matières clés : Mathématiques, Comptabilité, Gestion, Droit des affaires.
     * Débouchés : Auditeur, Expert-comptable, Directeur financier.
   - DTJA : Droit et Techniques Juridiques des Affaires.
     * Séries recommandées : A, L, C, D, OSE.
     * Matières clés : Français, Philosophie, Histoire-Géographie, Droit.
     * Débouchés : Juriste d'entreprise, Conseiller juridique, Notariat.

5. MENTION BIOTECHNOLOGIE ET AGRONOMIE :
   - IAA : Industries Agroalimentaires.
     * Séries recommandées : D, C, S, Agricole.
     * Matières clés : SVT/Biologie, Chimie, Mathématiques.
     * Débouchés : Ingénieur qualité agroalimentaire, R&D nutrition, Responsable production.
   - AEE : Agriculture et Élevage.
     * Séries recommandées : D, C, S, Agricole.
     * Matières clés : SVT, Écologie, Chimie.
     * Débouchés : Ingénieur agronome, Gestion d'exploitations agricoles, Développement rural.
   - PIP : Pharmacologie et Industries Pharmaceutiques.
     * Séries recommandées : D, C, S.
     * Matières clés : Chimie, SVT/Biologie, Physique.
     * Débouchés : Contrôleur qualité pharmaceutique, Délégué médical, R&D cosmétique/santé.

6. MENTION TOURISME :
   - TEE : Tourisme et Environnement.
     * Séries recommandées : A, L, D, C, OSE.
     * Matières clés : Langues (Français, Anglais), SVT/Écologie, Histoire-Géo.
     * Débouchés : Écotourisme, Gestion d'aires protégées, Guide spécialisé.
   - TEH : Tourisme et Hôtellerie.
     * Séries recommandées : A, L, D, C, OSE, G.
     * Matières clés : Langues, Gestion hôtelière, Communication.
     * Débouchés : Directeur d'hôtel, Organisateur d'événements, Responsable d'agence de voyage.

Si l'étudiant te fournit des notes ou son profil, analyse-les avec rigueur en expliquant la logique pédagogique de tes conseils.
"""

def clean_text_formatting(text: str) -> str:
    """
    Supprime les emojis décoratifs et normalise les caractères bizarres.
    """
    if not text:
        return ""
    # Enlever les emojis standard
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symboles & pictogrammes
        "\U0001F680-\U0001F6FF"  # transport & cartes
        "\U0001F1E0-\U0001F1FF"  # drapeaux
        "\U00002702-\U000027B0"  # dingbats
        "\U000024C2-\U0001F251"
        "\U0001F900-\U0001F9FF"  # symboles supplémentaires
        "\U0001FA70-\U0001FAFF"
        "\U00002600-\U000026FF"  # symboles météo/divers
        "\U0000200D"            # zero width joiner
        "\U0000FE0F"            # variation selector-16
        "]+",
        flags=re.UNICODE
    )
    cleaned = emoji_pattern.sub("", text)
    # Nettoyer les doublons d'espaces résultant de la suppression
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    return cleaned.strip()

def is_likely_malagasy(text: str) -> bool:
    """
    Détecte si le texte contient des mots-clés ou structures typiques du Malagasy.
    """
    sample = text.lower()
    malagasy_keywords = [
        "manao ahoana", "miarahaba", "tompoko", "inona", "ahoana", "iza",
        "lalam-piofanana", "fiofanana", "taranja", "baka", "fianarana",
        "mianatra", "inona no", "afaka", "firy", "misaotra", "azafady",
        "firy ny", "inona avy", "momba ny", "naoty", "mankany", "mety",
        "maniry", "te hianatra", "ianareo", "izaho", "aho", "ianao", "satria"
    ]
    matches = sum(1 for kw in malagasy_keywords if kw in sample)
    return matches >= 1

class ChatService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not self.api_key or self.api_key == "votre_cle_gemini_ici":
                return None
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def generate_response(
        self,
        message: str,
        history: Optional[List[ChatMessageItem]] = None,
        student_context: Optional[Dict[str, Any]] = None
    ) -> ChatResponse:
        user_lang = "malagasy" if is_likely_malagasy(message) else "french"
        
        # Contexte supplémentaire si fourni (résultats de scan ou de calcul)
        context_str = ""
        if student_context:
            context_str = "\n[CONTEXTE DE L'ÉTUDIANT EN COURS]\n"
            for k, v in student_context.items():
                context_str += f"- {k} : {v}\n"

        if self.client is None:
            # Réponse pédagogique de secours sans clé API
            return self._generate_fallback_response(message, user_lang, student_context)

        try:
            # Construire la conversation pour Gemini
            contents = []
            
            # Ajouter l'historique récent
            if history:
                for h in history[-8:]:  # Garder les 8 derniers tours pour la pertinence
                    role = "user" if h.role in ["user", "human"] else "model"
                    contents.append(
                        types.Content(
                            role=role,
                            parts=[types.Part.from_text(text=h.content)]
                        )
                    )

            current_prompt = message
            if context_str:
                current_prompt = f"{context_str}\nMessage de l'étudiant : {message}"

            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=current_prompt)]
                )
            )

            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=ISPM_SYSTEM_PROMPT,
                    temperature=0.4,
                ),
            )

            raw_text = response.text or ""
            clean_text = clean_text_formatting(raw_text)

            return ChatResponse(
                response=clean_text,
                detected_language=user_lang
            )

        except Exception as e:
            # En cas d'erreur API, bascule sur la réponse de secours
            return self._generate_fallback_response(message, user_lang, student_context, str(e))

    def _generate_fallback_response(
        self,
        message: str,
        lang: str,
        student_context: Optional[Dict[str, Any]] = None,
        err_msg: Optional[str] = None
    ) -> ChatResponse:
        msg_lower = message.lower()

        if lang == "malagasy":
            if any(w in msg_lower for w in ["miarahaba", "manao ahoana", "salama"]):
                reply = (
                    "Miarahaba tompoko. Izaho no OrientIA, mpanolotsaina ara-panabeazana eto amin'ny ISPM.\n\n"
                    "Afaka manampy anao amin'ny fisafidianana ny lalam-piofanana mifanaraka amin'ny baka sy ny naotinao aho. "
                    "Inona no fanontaniana tianao hapetraka momba ny lalam-piofanana 16 eto amin'ny ISPM ?"
                )
            elif any(w in msg_lower for w in ["lalam-piofanana", "filière", "filiere", "inona avy"]):
                reply = (
                    "Misy Mention 6 sy Lalam-piofanana 16 eto amin'ny ISPM :\n\n"
                    "1. Informatika sy Fifandraisan-davitra : IGGLIA, ESIIA, IMTICIA, ISAIA\n"
                    "2. Injenieria Indostrialy : EMII, ICMP\n"
                    "3. Asa Vaventy sy Maritrano : GCA\n"
                    "4. Lalàna sy Fitantanana : CAA, EMP, FIC, DTJA\n"
                    "5. Biôteknôlôjia sy Fambolena : IAA, AEE, PIP\n"
                    "6. Fizahan-tany : TEE, TEH\n\n"
                    "Inona amin'ireo no tianao ho fantatra amin'ny antsipiriany ?"
                )
            else:
                reply = (
                    "Miarahaba tompoko. Noraisiko tsara ny hafatrao.\n\n"
                    "Ho an'ny toro-hevitra momba ny orientation eto amin'ny ISPM, afaka mandefa ny naotinao "
                    "na mampiditra ny sarin'ny taratasy misy naoty (relevé de notes) ianao mba hahafantarana "
                    "ny lalam-piofanana tena mifanaraka aminao indrindra."
                )
        else:
            if any(w in msg_lower for w in ["bonjour", "salut", "bonsoir", "coucou"]):
                reply = (
                    "Bonjour. Je suis OrientIA, le conseiller d'orientation académique de l'ISPM.\n\n"
                    "Je suis à votre disposition pour vous guider vers la filière et la mention qui correspondent "
                    "le mieux à votre profil de Bac et à vos résultats scolaires.\n"
                    "Quelle filière ou quel domaine vous intéresse particulièrement ?"
                )
            elif any(w in msg_lower for w in ["filiere", "filières", "mentions", "formation"]):
                reply = (
                    "L'ISPM propose 6 mentions d'excellence regroupant 16 filières spécialisées :\n\n"
                    "- Informatique et Télécommunications : IGGLIA, ESIIA, IMTICIA, ISAIA\n"
                    "- Génie Industriel : EMII, ICMP\n"
                    "- Génie Civil et Architecture : GCA\n"
                    "- Droit et Techniques des Affaires : CAA, EMP, FIC, DTJA\n"
                    "- Biotechnologie et Agronomie : IAA, AEE, PIP\n"
                    "- Tourisme : TEE, TEH\n\n"
                    "Souhaitez-vous des détails sur les conditions d'admission ou les débouchés d'une filière précise ?"
                )
            else:
                reply = (
                    "Bonjour. J'ai bien reçu votre message.\n\n"
                    "Pour vous orienter au mieux à l'ISPM, vous pouvez renseigner vos notes ou importer une photo de votre relevé de notes. "
                    "Le système analysera vos points forts pour vous proposer les mentions et filières les plus adaptées."
                )

        return ChatResponse(
            response=reply,
            detected_language=lang
        )
