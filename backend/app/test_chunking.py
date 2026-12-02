
from pdf_loader import extract_text
from chunking import split_text

pdf_path = "../../uploads/AI_ML_Notes.pdf"

text = extract_text(pdf_path)

chunks = split_text(text)

print("Total characters:", len(text))
print("Total chunks:", len(chunks))

print("\nFirst chunk:")
print(chunks[0])
