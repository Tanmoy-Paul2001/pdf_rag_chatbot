
import chromadb
from pathlib import Path
import uuid


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Create a persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db")
)

# Create or connect to a collection
collection = client.get_or_create_collection(
    name="pdf_documents",
    metadata={"hnsw:space": "cosine"}
)


# Store PDF chunks and their embeddings
def store_chunks(chunks, embeddings):

    document_id = uuid.uuid4().hex
    ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings
    )

    print("Chunks stored successfully!")


# Search for relevant chunks
def search_similar(query_embedding, top_k=3):

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_chunks)
    )

    retrieved_chunks = []

    for i in range(len(results["ids"][0])):

        chunk = results["documents"][0][i]

        distance = results["distances"][0][i]

        similarity = 1 - distance

        retrieved_chunks.append({
            "chunk": chunk,
            "score": similarity
        })

    return retrieved_chunks

