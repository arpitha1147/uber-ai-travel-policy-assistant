import pickle
from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from ingestion import ingest_policies

MODEL_NAME = "all-MiniLM-L6-v2"
INDEX_DIR = Path("data/vector_store")
INDEX_FILE = INDEX_DIR / "policy.index"
META_FILE = INDEX_DIR / "chunks.pkl"

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def build_vector_store() -> None:
    """Ingest policy docs, generate embeddings, and save a local FAISS index."""
    chunks = ingest_policies()
    if not chunks:
        raise ValueError("No chunks found to embed.")

    model = get_model()
    texts = [c["text"] for c in chunks]
    print(f"\nGenerating embeddings for {len(texts)} chunks using {MODEL_NAME}...")
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype="float32")

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product on normalized vectors = cosine similarity
    index.add(embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_FILE))
    with open(META_FILE, "wb") as f:
        pickle.dump(chunks, f)

    print(f"Saved FAISS index ({index.ntotal} vectors) to {INDEX_DIR}/")


def search_policy(query: str, top_k: int = 3) -> list[dict]:
    """Return top_k most relevant policy chunks with similarity scores."""
    if not INDEX_FILE.exists() or not META_FILE.exists():
        build_vector_store()

    index = faiss.read_index(str(INDEX_FILE))
    with open(META_FILE, "rb") as f:
        chunks = pickle.load(f)

    model = get_model()
    query_vec = model.encode([query], normalize_embeddings=True)
    query_vec = np.array(query_vec, dtype="float32")

    scores, indices = index.search(query_vec, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        results.append(
            {
                "score": round(float(score), 4),
                "text": chunks[idx]["text"],
                "metadata": chunks[idx]["metadata"],
            }
        )
    return results


if __name__ == "__main__":
    build_vector_store()

    test_query = "Can I use Uber for an airport trip late at night?"
    print(f"\nTest Query: {test_query}")
    print("-" * 50)
    for rank, res in enumerate(search_policy(test_query, top_k=3), start=1):
        print(f"{rank}. Source: {res['metadata']['source']} | Score: {res['score']}")
        print(f"   {res['text'][:140].replace(chr(10), ' ')}...\n")