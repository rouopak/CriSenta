from fastapi import FastAPI
from app.schemas import ChatRequest, ChatResponse
from app.config import settings
from curb.agent import Agent
from curb.llm.factory import get_provider

provider=get_provider(settings.llm_provider)
agent=Agent(provider)


app=FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

@app.get("/checkup")
def home():
    return {"message":"CriSenta is runnin'"}

@app.post("/chat",response_model=ChatResponse)
def chat(request: ChatRequest):
    answer=agent.run(request.message)
    return ChatResponse(response=answer)

