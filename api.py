from fastapi import FastAPI
from pydantic import BaseModel,Field
import os
import uvicorn
from dotenv import load_dotenv
import asyncio

load_dotenv()
PORT=int(os.getenv("PORT",800))
APP_HOST=os.getenv("APP_HOST","127.0.0.1")

class QuestionRequest(BaseModel):
    question: str=Field(min_length=1,max_length=1000)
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
    return {
        "question":request.question,
        "answer":"Your question has been received. AI-powered answers will be implemented soon."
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