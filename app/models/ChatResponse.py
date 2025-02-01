from pydantic import BaseModel

class ChatResponse(BaseModel):
    answer: str
    session_id: str
    history: str  # or List[str] if you want array format