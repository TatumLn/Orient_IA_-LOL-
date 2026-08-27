from google import genai
from google.genai import types
from app.config import settings


class GeminiEmbeddingService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._client = None
        self.model = "gemini-embedding-001"

    @property
    def client(self):
        if self._client is None:
            if not self.api_key:
                raise ValueError("GEMINI_API_KEY n'est pas définie.")
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def get_embedding(self, text: str) -> list[float]:
        response = self.client.models.embed_content(
            model=self.model,
            contents=text,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
        )
        return response.embeddings[0].values

    def get_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        response = self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
        )
        return [e.values for e in response.embeddings]


embedding_service = GeminiEmbeddingService()
