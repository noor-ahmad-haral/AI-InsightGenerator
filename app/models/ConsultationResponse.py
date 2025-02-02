from pydantic import BaseModel
class ConsultationResponse(BaseModel):
    session_id: str
    content: str 
    actions: dict
    metadata: dict