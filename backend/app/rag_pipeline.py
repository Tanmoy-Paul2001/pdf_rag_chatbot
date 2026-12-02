
import requests

from embeddings import create_embeddings
from vector_store import search_similar


OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "qwen2.5:1.5b"


def ask_question(question):

    # Step 1: Convert question into an embedding
    question_embedding = create_embeddings([question])[0]

    # Step 2: Retrieve relevant chunks from ChromaDB
    results = search_similar(question_embedding, top_k=3)

    if not results:
        return "No document data found. Please upload a PDF first."

    # Step 3: Combine retrieved chunks into context
    context = "\n\n".join(
        result["chunk"] for result in results
    )

    # Step 4: Create the prompt
    prompt = f"""
You are a helpful assistant.
Answer the user's question using ONLY the provided context.

If the answer is not available in the context,
clearly say that the information is not available in the document.

Context:
{context}

Question:
{question}

Answer:
"""

    # Step 5: Send prompt to Qwen LLM
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    # Step 6: Return generated answer
    return response.json()["response"]
