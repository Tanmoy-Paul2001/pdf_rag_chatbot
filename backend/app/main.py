
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pathlib import Path
import shutil
import uuid
from fastapi.middleware.cors import CORSMiddleware

from pdf_loader import extract_text
from chunking import split_text
from embeddings import create_embeddings
from vector_store import store_chunks
from rag_pipeline import ask_question



app = FastAPI(title="PDF RAG Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Find the main project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Create uploads folder if it does not exist
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


# Request format for asking questions
class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "PDF RAG Chatbot API is running!"}


# Upload PDF endpoint
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Generate a unique filename
    filename = f"{uuid.uuid4().hex}.pdf"
    pdf_path = UPLOAD_DIR / filename

    # Save uploaded PDF
    with pdf_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract text
    text = extract_text(str(pdf_path))

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in this PDF."
        )

    # Split text into chunks
    chunks = split_text(text)

    # Generate embeddings
    embeddings = create_embeddings(chunks)

    # Store chunks in ChromaDB
    store_chunks(chunks, embeddings)

    return {
        "message": "PDF uploaded and processed successfully!",
        "filename": filename,
        "total_chunks": len(chunks)
    }


# Ask question endpoint
@app.post("/ask")
def ask(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    answer = ask_question(request.question)

    return {
        "question": request.question,
        "answer": answer
    }
