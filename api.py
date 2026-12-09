from fastapi import FastAPI
from pydantic import BaseModel,Field
import os
import uvicorn
from dotenv import load_dotenv
import asyncio
from sentence_transformers import SentenceTransformer
import pathlib
from Rag import chunk,embed

load_dotenv()
PORT=int(os.getenv("PORT",800))
APP_HOST=os.getenv("APP_HOST","127.0.0.1")

model=SentenceTransformer("all-MiniLM-L6-v2")
BASE_DIR=pathlib.Path(__file__).resolve().parent
chunks_map,chunks=chunk.chunk_list(BASE_DIR/"Policies")

class QuestionRequest(BaseModel):
    question: str=Field(min_length=1,max_length=1000)

class Citation(BaseModel):
    doc_id: str
    section: str
    quote: str

class AskResponse(BaseModel):
    question: str
    answered: bool
    answer: str
    citations: list[Citation]
app=FastAPI(
    title="Company Policy Q&A Assistant",
    description="API for answering questions using company policies",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message":"Company Policy Q&A Assistant API is running"
    }

@app.post("/ask")
def ask_question(request: QuestionRequest):
    if not request.question.strip() or len(request.question)>1000:
        return {
            "error":"Question is required"
        }
    result=embed.embed_documents(request.question,model,chunks,chunks_map)
    
    final_result=[]
    for i in range(len(result)):
        cites={
        "doc_id":chunks_map[result[i][1]][0],
        "section":chunks_map[result[i][1]][1],
        "quote":result[i][1]
        }
        final_result.append(cites)

    return {
        "question":request.question,
        "answered":False,
        "answer":"The policy assistant is not connected to the policty documents yet.",
        "citations":[final_result]

    }



@app.get("/health")
def health_check():

    return {
        "status":"ok"
    }

if __name__=="__main__":
    uvicorn.run(
        "api:app",
        host=APP_HOST,
        port=PORT,
        reload=True
    )