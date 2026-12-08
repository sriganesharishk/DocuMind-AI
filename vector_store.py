import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    device="cpu",
    local_files_only=True
)


def create_chunks(text, chunk_size=150, overlap=30):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

        if i + chunk_size >= len(words):
            break

    return chunks


def create_index(chunks):
    embeddings = model.encode(
        chunks,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return index


def search_documents(question, index, chunks, top_k=3):
    query = model.encode(
        [question],
        normalize_embeddings=True
    )

    query = np.asarray(query, dtype="float32")

    scores, indices = index.search(
        query,
        min(top_k, len(chunks))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0:
            results.append({
                "text": chunks[idx],
                "score": float(score)
            })

    return results
