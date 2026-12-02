
from pdf_loader import extract_text
from chunking import split_text
from embeddings import create_embeddings


pdf_path = "../../uploads/AI_ML_Notes.pdf"

# Step 1: Extract PDF text
text = extract_text(pdf_path)

# Step 2: Split text into chunks
chunks = split_text(text)

# Step 3: Generate embeddings
vectors = create_embeddings(chunks)

# Step 4: Display results
print("Total chunks:", len(chunks))
print("Total vectors:", len(vectors))

print("\nFirst vector:")
print(vectors[0])

print("\nVector dimensions:", len(vectors[0]))
