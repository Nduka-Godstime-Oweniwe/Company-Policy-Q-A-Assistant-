from fastapi import FastAPI
from pydantic import BaseModel,Field
import os
import uvicorn
from dotenv import load_dotenv
import asyncio
from sentence_transformers import SentenceTransformer
import pathlib
from Rag import chunk,embed,llm

load_dotenv()
PORT=int(os.getenv("PORT",8000))
APP_HOST=os.getenv("APP_HOST","127.0.0.1")

model=SentenceTransformer("all-MiniLM-L6-v2")
BASE_DIR=pathlib.Path(__file__).resolve().parent
chunks_map,chunks=chunk.chunk_list(BASE_DIR/"Policies")
embeddings=model.encode(chunks)
maps=zip(chunks,embeddings)
for a,b in maps:
    chunks_map[a].append(b)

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
    result=embed.embed_documents(request.question,model,chunks,embeddings)
    response,nums=llm.get_response(result,request.question)
    if response is None:
        return {
            "question":request.question,
            "answered":False,
            "answer":"None",
            "citations":[]
        }
    final_result=[]
    
    if response=="None" or nums==[]:
        return{
            "question":request.question,
            "answered":True,
            "answer":response,
            "citations":[]

        }
    
  
    for i in nums:
        cites={
        "doc_id":chunks_map[result[i-1][1]][0],
        "section":chunks_map[result[i-1][1]][1],
        "quote":result[i-1][1]
        }
        final_result.append(cites)
    print(response)
    
    return {
        "question":request.question,
        "answered":True,
        "answer":response,
        "citations":final_result

    }

# def test(question):
#     result=embed.embed_documents(question,model,chunks,chunks_map)
#     response=llm.get_response(result,question)
#     # response="response"
#     final_result=[]
#     for i in range(len(result)):
#         cites={
#         "doc_id":chunks_map[result[i][1]][0],
#         "section":chunks_map[result[i][1]][1],
#         "quote":result[i][1]
#         }
#         final_result.append(cites)

#     return {
#         "question":question,
#         "answered":False,
#         "answer":response,
#         "citations":[final_result]

#     }

# print(test("How many days annual leave do i have after probation?"))
@app.get("/health")
def health_check():

    return {
        "status":"ok"
    }

if __name__=="__main__":
    uvicorn.run(
        app,
        host=APP_HOST,
        port=PORT,
        reload=False,
        log_level="debug"
    )