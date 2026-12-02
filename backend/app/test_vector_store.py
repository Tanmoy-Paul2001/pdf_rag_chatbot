
from pdf_loader import extract_text
from chunking import split_text
from embeddings import create_embeddings

from vector_store import store_chunks, search_similar


pdf_path = "../../uploads/AI_ML_Notes.pdf"

# Step 1: Extract text
text = extract_text(pdf_path)

# Step 2: Split into chunks
chunks = split_text(text)

# Step 3: Generate embeddings
chunk_embeddings = create_embeddings(chunks)

# Step 4: Store chunks in ChromaDB
store_chunks(chunks, chunk_embeddings)

# Step 5: Ask a question
question = "What is artificial intelligence?"

# Step 6: Generate question embedding
question_embedding = create_embeddings([question])[0]

# Step 7: Search ChromaDB
results = search_similar(question_embedding, top_k=3)

# Step 8: Display results
print("\nRetrieved results:\n")

for result in results:

    print("Similarity:", result["score"])
    print("Text:", result["chunk"])
    print("-" * 50)

