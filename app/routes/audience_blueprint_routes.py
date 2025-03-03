from fastapi import APIRouter, Form, File, UploadFile, HTTPException
from typing import Optional
from app.services.audience_blueprint_service import generate_audience_blueprint
from pydantic import EmailStr

router = APIRouter()

@router.post("/generate-blueprint")
async def get_questions(
    name: str = Form(...),
    company: str = Form(...),
    email: EmailStr = Form(...),
    industry: str = Form(...),
    business_need: str = Form(...),
    budget: str = Form(...),
    timeline: str = Form(...),
    file: Optional[UploadFile] = File(None)  # Optional file upload
):
    
    return await generate_audience_blueprint(name, company, email, industry, business_need, budget, timeline, file)
