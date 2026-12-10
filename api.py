
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
import time
import os
import uvicorn
from dotenv import load_dotenv
# start=time.time()
from sentence_transformers import SentenceTransformer
# end=time.time()
# print(f"SentenceTransformer imported in {end-start} seconds.")
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables before importing Rag modules
load_dotenv(BASE_DIR / ".env")

from Rag import chunk, embed, llm


# Environment configuration
try:
    PORT = int(os.getenv("PORT", 8000))
except ValueError:
    PORT = 8000
try:
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
except ValueError:
    APP_HOST = "127.0.0.1"  


# Load embedding model
# start=time.time()
try:
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
    model = SentenceTransformer(EMBEDDING_MODEL)
except:
    model=SentenceTransformer("all-MiniLM-L6-v2")
# end=time.time()
# print(f"Model loaded in {end-start} seconds.")


# Load and process policy documents
# start=time.time()
chunks_map, chunks = chunk.chunk_list(BASE_DIR / "Policies")
# end=time.time()
# print(f"Policy documents loaded and processed in {end-start} seconds.")

if not chunks:
    raise RuntimeError("No policy chunks were loaded.")

# Generate embeddings once when the application starts
# start=time.time()
embeddings = model.encode(chunks)
# end=time.time()
# print(f"Embeddings generated in {end-start} seconds.")

# Attach embeddings to their corresponding chunks
# start=time.time()
for text, embedding in zip(chunks, embeddings):
    chunks_map[text].append(embedding)
# end=time.time()
# print(f"Embeddings attached to chunks in {end-start} seconds.")


# Request schema
class QuestionRequest(BaseModel):

    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        if not value.strip():
            raise ValueError("Question cannot be empty.")

        return value


# Citation schema
class Citation(BaseModel):
    doc_id: str
    section: str
    quote: str


# Response schema
class AskResponse(BaseModel):
    question: str
    answered: bool
    answer: str
    citations: list[Citation]


app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="API for answering questions using company policies",
    version="1.0.0"
)


# Handle invalid requests
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):

    return JSONResponse(
        status_code=422,
        content={
            "error": "Question must contain 1 to 1000 non-whitespace characters."
        }
    )


# Handle unexpected internal errors
@app.exception_handler(Exception)
async def internal_exception_handler(request, exc):

    print(f"Internal server error: {exc}")

    return JSONResponse(
        status_code=500,
        content={
            "error": "An internal server error occurred."
        }
    )


@app.get("/")
def home():

    return {
        "message": "Company Policy Q&A Assistant API is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "ok"
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(request: QuestionRequest):

    # Retrieve the most relevant policy chunks
    result = embed.embed_documents(
        request.question,
        model,
        chunks,
        embeddings
    )

    # Generate an answer using Gemini
    response, nums = llm.get_response(
        result,
        request.question
    )

    # A missing response indicates an internal failure
    if response is None:
        raise RuntimeError("The language model failed to generate a response.")

    # Handle questions not covered by the policy documents
    if response == "None" or not nums:

        return {
            "question": request.question,
            "answered": False,
            "answer": "The policy documents do not contain information about this.",
            "citations": []
        }

    # Construct citations
    final_result = []

    for i in nums:

        # Ensure citation number is valid
        if i < 1 or i > len(result):
            raise RuntimeError("The language model returned an invalid citation.")

        retrieved_chunk = result[i - 1][1]

        # Retrieve document metadata
        metadata = chunks_map.get(retrieved_chunk)

        if metadata is None or len(metadata) < 2:
            raise RuntimeError("Citation metadata could not be found.")

        cites = {
            "doc_id": metadata[0],
            "section": metadata[1],
            "quote": retrieved_chunk
        }

        final_result.append(cites)

    # Return successful answer
    return {
        "question": request.question,
        "answered": True,
        "answer": response,
        "citations": final_result
    }


if __name__ == "__main__":

    uvicorn.run(
        app,
        host=APP_HOST,
        port=PORT,
        reload=False,
        log_level="debug"
    )
