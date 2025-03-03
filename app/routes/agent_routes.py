from fastapi import APIRouter
from pydantic import BaseModel
from app.services.supervisor import agent_api


router = APIRouter()

class QueryRequest(BaseModel):
    messages: list

@router.post("/ask-agent")
async def query_agent(request: QueryRequest):
    """
    Route to handle user queries and get AI-generated responses.
    """
    result = agent_api.invoke({"messages": request.messages})
    return {"response": result}