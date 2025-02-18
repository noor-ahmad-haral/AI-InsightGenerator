from fastapi import APIRouter
from app.models.form_model import FormData
from app.services.question_service import generate_questions

router = APIRouter(prefix="/questions",)

@router.post("/generate")
async def get_questions(form_data: FormData):
    return await generate_questions(form_data)
