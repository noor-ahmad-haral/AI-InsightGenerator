import json
from fastapi import APIRouter, Form
from langchain_openai import ChatOpenAI
from app.models.form_model import FormData
from app.models.response_model import QuestionsResponse
from app.core.config import settings
from app.services.llm import llm
from pydantic import BaseModel
from typing import List

async def generate_questions(name: str, company: str, industry: str, business_need: str, budget: str, timeline: str):
    #Print form data
    print("Form Data Received:", name, company, industry, business_need, budget, timeline)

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

    # Get response from LLM
    response = llm.invoke([
        {
            "role": "system",
            "content": "You are an expert business consultant. Your task is to generate insightful and strategic questions to better understand the client's business needs and challenges."
        },
        {
            "role": "user",
            "content": prompt
        }
    ])

    try:
        response_json = json.loads(response.content.strip())
        generated_questions = response_json.get("questions", [])
    except json.JSONDecodeError:
        generated_questions = ["Error: Invalid JSON response from LLM"]

    return {
        "form_data": {
            "name": name,
            "company": company,
            "industry": industry,
            "business_need": business_need,
            "budget": budget,
            "timeline": timeline
        },
        "generated_questions": generated_questions
    }