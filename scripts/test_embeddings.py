import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("\n========== MODEL DOWNLOAD & LOAD ==========")

model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

print("PASS: Embedding model loaded")

print("\n========== EMBEDDING GENERATION ==========")

texts = [
    "Golden Temple is a famous tourist attraction in Amritsar.",
    "Manali is a popular hill station in Himachal Pradesh.",
    "Jaipur is famous for its forts and palaces."
]

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

print("Embedding shape:", embeddings.shape)

assert embeddings.shape == (3, 384)
assert np.isfinite(embeddings).all()

print("PASS: 384-dimensional embeddings generated")

print("\n========== FAISS VECTOR SEARCH ==========")

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)
index.add(embeddings.astype("float32"))

query = model.encode(
    ["Tell me about Amritsar tourism"],
    convert_to_numpy=True,
    normalize_embeddings=True
).astype("float32")

scores, indices = index.search(query, 2)

print("Retrieved document indexes:", indices[0])
print("Similarity scores:", scores[0])

assert indices[0][0] == 0

print("PASS: FAISS semantic retrieval verified")

print("\n========== FINAL REPORT ==========")
print("Embedding model: READY")
print("Embedding dimension:", dimension)
print("FAISS index:", index.ntotal, "vectors")
print("RESULT: ALL TESTS PASSED")
