from pydantic import BaseModel

class ConsultationRequest(BaseModel):
    business_need: str
    budget: str
    timeline: str

class Metadata(BaseModel):
    model: str
    tokens: dict

# app/models/schemas.py
from pydantic import BaseModel

class ChatResponse(BaseModel):
    answer: str
    session_id: str
    history: str  # or List[str] if you want array format

class ConsultationResponse(BaseModel):
    session_id: str
    content: str 
    metadata: dict