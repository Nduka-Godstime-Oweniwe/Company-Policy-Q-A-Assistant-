from fastapi import FastAPI
import os
import uvicorn
from dotenv import load_dotenv
load_dotenv()
PORT=int(os.getenv("PORT",800))
APP_HOST=os.getenv("APP_HOST","127.0.0.1")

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


if __name__=="__main__":
    uvicorn.run(
        "api:app",
        host=APP_HOST,
        port=PORT,
        reload=True
    )