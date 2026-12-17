from fastapi import FastAPI, HTTPException
from app.schemas import ChatRequest, ChatResponse
from app.config import settings
from curb.llm import generate_response


app=FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

@app.get("/checkup")
def home():
    return {"message":"CriSenta is runnin'"}

@app.post("/chat",response_model=ChatResponse)
def chat(request: ChatRequest):
    answer=generate_response(request.message)
    return ChatResponse(response=answer)

