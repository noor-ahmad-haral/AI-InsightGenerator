from fastapi import APIRouter, Form, File, UploadFile, HTTPException
from typing import Optional
from app.services.question_service import generate_questions

router = APIRouter(prefix="/questions")

@router.post("/generate")
async def get_questions(
    name: str = Form(...),
    company: str = Form(...),
    industry: str = Form(...),
    business_need: str = Form(...),
    budget: str = Form(...),
    timeline: str = Form(...),
    file: Optional[UploadFile] = File(None)  # Optional file upload
):
    # if budget <= 0:
    #     raise HTTPException(status_code=400, detail="Budget must be greater than zero.")
    
    return await generate_questions(name, company, industry, business_need, budget, timeline, file)
