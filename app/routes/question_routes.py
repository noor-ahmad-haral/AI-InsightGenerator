import json
from fastapi import APIRouter, Form
from app.services.question_service import generate_questions

router = APIRouter(prefix="/questions")

@router.post("/generate")
async def get_questions(
    name: str = Form(...),
    company: str = Form(...),
    industry: str = Form(...),
    business_need: str = Form(...),
    budget: str = Form(...),
    timeline: str = Form(...)
):
    return await generate_questions(name, company, industry, business_need, budget, timeline)
