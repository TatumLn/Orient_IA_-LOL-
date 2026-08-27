import json
from pathlib import Path
from app.domains.rag.schemas import FiliereChunk


CORPUS_PATH = Path(__file__).parent.parent.parent.parent / "data" / "Ontologie_Tsinjo" / "corpus_pedagogique.json"


def load_corpus() -> list[FiliereChunk]:
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [FiliereChunk(**item) for item in data]


def filiere_to_document(chunk: FiliereChunk) -> str:
    """Transforme une filière en document textuel pour l'embedding."""
    parts = [
        f"Filière : {chunk.id} - {chunk.titre}",
        f"Mention : {chunk.mention}",
        f"Domaine : {chunk.domaine}",
        f"Description : {chunk.description}",
        f"Niveaux : {', '.join(chunk.niveaux)}",
        f"Diplômes : {', '.join(chunk.diplomes)}",
        f"Séries BAC autorisées : {', '.join(chunk.series_bac_autorisees)}",
        f"Seuil minimum : {chunk.seuil_min}/20",
        f"Matières clés : {', '.join(chunk.matieres_cles)}",
        f"Compétences développées : {', '.join(chunk.competences_developpees)}",
        f"Prérequis : {', '.join(chunk.prerequis)}",
        f"Débouchés professionnels : {', '.join(chunk.debouches_professionnels)}",
        f"Passerelles : {', '.join(chunk.passerelles)}",
    ]
    return "\n".join(parts)


def filiere_to_metadata(chunk: FiliereChunk) -> dict:
    """Extrait les métadonnées pour ChromaDB."""
    return {
        "type": "filiere",
        "code": chunk.id,
        "mention": chunk.mention,
        "domaine": chunk.domaine,
        "seuil_min": str(chunk.seuil_min),
    }
