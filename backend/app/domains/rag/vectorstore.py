import chromadb
from pathlib import Path
from app.domains.rag.chunker import load_corpus, filiere_to_document, filiere_to_metadata
from app.domains.rag.embeddings import embedding_service


CHROMA_DIR = Path(__file__).parent.parent.parent.parent / "chroma_db"
COLLECTION_NAME = "orientia_corpus"


class VectorStore:
    def __init__(self):
        self._client = None
        self._collection = None

    @property
    def client(self):
        if self._client is None:
            self._client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        return self._client

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def index_corpus(self):
        """Indexe tout le corpus pédagogique dans ChromaDB."""
        corpus = load_corpus()
        existing_ids = set(self.collection.get()["ids"])

        documents = []
        embeddings = []
        metadatas = []
        ids = []

        for chunk in corpus:
            if chunk.id in existing_ids:
                continue
            doc = filiere_to_document(chunk)
            meta = filiere_to_metadata(chunk)
            emb = embedding_service.get_embedding(doc)

            documents.append(doc)
            embeddings.append(emb)
            metadatas.append(meta)
            ids.append(chunk.id)

        if ids:
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids,
            )

        return len(ids)

    def query(self, query_text: str, n_results: int = 5) -> list[dict]:
        """Recherche sémantique dans le corpus."""
        query_emb = embedding_service.get_embedding(query_text)
        results = self.collection.query(
            query_embeddings=[query_emb],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )
        output = []
        for i in range(len(results["ids"][0])):
            output.append({
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
        return output

    def count(self) -> int:
        return self.collection.count()


vector_store = VectorStore()
