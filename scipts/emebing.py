from backend.embeddings.embedding_service import EmbeddingService

service = EmbeddingService()

vector = service.generate_embedding(
    "Python FastAPI Docker"
)

print(len(vector))
print(vector[:10])
