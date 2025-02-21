from fastapi import APIRouter, Form, File, UploadFile, HTTPException
from typing import Optional
from app.services.question_service import generate_questions
from pydantic import EmailStr

router = APIRouter(prefix="/questions")

@router.post("/generate")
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
    
    return await generate_questions(name, company, email, industry, business_need, budget, timeline, file)
