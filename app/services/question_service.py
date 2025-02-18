import json
from fastapi import APIRouter, Form
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.services.llm import llm

router = APIRouter()

@router.post("/generate-questions")
async def generate_questions(
    name: str = Form(...),
    company: str = Form(...),
    industry: str = Form(...),
    business_need: str = Form(...),
    budget: str = Form(...),
    timeline: str = Form(...)
):
    # Store form data
    form_data = {
        "name": name,
        "company": company,
        "industry": industry,
        "business_need": business_need,
        "budget": budget,
        "timeline": timeline
    }
    # Debug: Print form data
    print("Form Data Received:", form_data)

    # Construct the prompt
    prompt = f"""
    Generate 6 relevant and personalized questions based on the following user details in JSON format.
    Ensure each question is under the 'questions' key in an array.

    User Details:
    Name: {name}
    Company: {company}
    Industry: {industry}
    Business Need: {business_need}
    Budget: {budget}
    Timeline: {timeline}

    Return the output in the following format:
    {{
        "questions": [
            "Question 1?",
            "Question 2?",
            "Question 3?",
            "Question 4?",
            "Question 5?",
            "Question 6?"
        ]
    }}
    """

    # Get response
    response = llm.invoke([{"role": "system", "content": "You are a helpful assistant."},
                           {"role": "user", "content": prompt}])

    try:
        response_json = json.loads(response.content.strip())
        generated_questions = response_json.get("questions", [])
    except json.JSONDecodeError:
        generated_questions = ["Error: Invalid JSON response from LLM"]

    # Return both form data and generated questions
    return {
        "form_data": form_data,
        "generated_questions": generated_questions
    }
