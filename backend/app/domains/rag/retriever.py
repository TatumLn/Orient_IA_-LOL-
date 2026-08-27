from app.domains.rag.vectorstore import vector_store


def rechercher_formations(query: str, n_results: int = 5) -> dict:
    """Recherche les filières correspondant à une requête sémantique."""
    results = vector_store.query(query_text=query, n_results=n_results)
    formations = []
    for r in results:
        formations.append({
            "code": r["id"],
            "score_similarite": round(1 - r["distance"], 3),
            "metadata": r["metadata"],
        })
    return {"query": query, "formations": formations}


def verifier_prerequis(code_filiere: str, serie_bac: str) -> dict:
    """Vérifie si une série BAC est éligible pour une filière."""
    from app.domains.rag.chunker import load_corpus
    corpus = load_corpus()
    filiere = next((f for f in corpus if f.id == code_filiere.upper()), None)

    if not filiere:
        return {"error": f"Filière '{code_filiere}' introuvable"}

    eligible = serie_bac.upper() in [s.upper() for s in filiere.series_bac_autorisees]
    return {
        "code_filiere": filiere.id,
        "nom_filiere": filiere.titre,
        "serie_bac": serie_bac,
        "eligible": eligible,
        "seuil_min": filiere.seuil_min,
        "series_autorisees": filiere.series_bac_autorisees,
        "prerequis": filiere.prerequis,
    }


def comparer_parcours(codes: list[str]) -> dict:
    """Compare plusieurs filières côte à côte."""
    from app.domains.rag.chunker import load_corpus
    corpus = load_corpus()
    filieres = [f for f in corpus if f.id in [c.upper() for c in codes]]

    if len(filieres) < 2:
        return {"error": "Il faut au moins 2 filières valides pour comparer"}

    comparaison = []
    for f in filieres:
        comparaison.append({
            "code": f.id,
            "nom": f.titre,
            "mention": f.mention,
            "domaine": f.domaine,
            "seuil_min": f.seuil_min,
            "competences": f.competences_developpees,
            "debouches": f.debouches_professionnels,
            "series_autorisees": f.series_bac_autorisees,
        })
    return {"comparaison": comparaison}


def rechercher_competences(domaine_ou_metier: str) -> dict:
    """Trouve les filières liées à un domaine ou métier donné."""
    from app.domains.rag.chunker import load_corpus
    corpus = load_corpus()
    query_lower = domaine_ou_metier.lower()

    resultats = []
    for f in corpus:
        score = 0
        texte = " ".join([
            f.domaine, f.titre, f.mention,
            " ".join(f.competences_developpees),
            " ".join(f.debouches_professionnels),
        ]).lower()
        if query_lower in texte:
            score = texte.count(query_lower)
            resultats.append({
                "code": f.id,
                "nom": f.titre,
                "score_relevance": score,
                "competences": f.competences_developpees,
                "debouches": f.debouches_professionnels,
            })

    resultats.sort(key=lambda x: x["score_relevance"], reverse=True)
    return {"query": domaine_ou_metier, "resultats": resultats[:5]}


def identifier_debouches(code_filiere: str) -> dict:
    """Retourne les débouchés professionnels d'une filière."""
    from app.domains.rag.chunker import load_corpus
    corpus = load_corpus()
    filiere = next((f for f in corpus if f.id == code_filiere.upper()), None)

    if not filiere:
        return {"error": f"Filière '{code_filiere}' introuvable"}

    return {
        "code_filiere": filiere.id,
        "nom_filiere": filiere.titre,
        "debouches_professionnels": filiere.debouches_professionnels,
    }


def expliquer_recommandation(profil_notes: dict, code_filiere: str) -> dict:
    """Explique pourquoi une filière est recommandée pour un profil donné."""
    from app.domains.rag.chunker import load_corpus
    from app.domains.expert_engine.engine import MoteurOrientationExpertISPM
    from app.domains.expert_engine.schemas import ProfilEtudiantInput

    corpus = load_corpus()
    filiere = next((f for f in corpus if f.id == code_filiere.upper()), None)

    if not filiere:
        return {"error": f"Filière '{code_filiere}' introuvable"}

    profil = ProfilEtudiantInput(**profil_notes)
    moteur = MoteurOrientationExpertISPM()
    evaluation = moteur.evaluer_toutes_les_filieres(profil)
    result = next((f for f in evaluation.filieres if f.code_filiere == code_filiere.upper()), None)

    return {
        "code_filiere": filiere.id,
        "nom_filiere": filiere.titre,
        "moyenne_ponderee": evaluation.moyenne_ponderee,
        "score_global": result.probabilite if result else None,
        "justification": result.justification if result else "Non évalué",
        "competences": filiere.competences_developpees,
        "debouches": filiere.debouches_professionnels,
        "pourquoi": f"Basé sur vos notes et votre série, {filiere.titre} ({filiere.id}) est évaluée à {result.probabilite}% de pertinence. {result.justification if result else ''}",
    }
