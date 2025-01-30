from pydantic import BaseModel

class ConsultationRequest(BaseModel):
    business_need: str
    budget: str
    timeline: str

class Metadata(BaseModel):
    model: str
    tokens: dict

class ConsultationResponse(BaseModel):
    content: str
    metadata: Metadata
    
    