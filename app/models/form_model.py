from pydantic import BaseModel
from fastapi import Form

class FormData(BaseModel):
    name: str = Form(...)
    company: str = Form(...)
    industry: str = Form(...)
    business_need: str = Form(...)
    budget: str = Form(...)
    timeline: str = Form(...)
