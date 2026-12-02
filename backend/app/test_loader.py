
from pdf_loader import extract_text

pdf_path = "../../uploads/AI_ML_Notes.pdf"

text = extract_text(pdf_path)

print(text)
