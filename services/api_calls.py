from fastapi import HTTPException
import anthropic
from app.core.config import ANTHROPIC_API_KEY
from app.core.logger import logger
import requests

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def fetch_response(prompt: str, model: str) -> str:
    try:
        response = client.messages.create(
            model=model,
            system="You are a highly skilled business consultant specializing in delivering tailored digital solutions to meet client needs. Your primary goal is to deeply understand the client’s objectives, challenges, budget, and timeline, and recommend the most effective services from the following offerings Branding & Graphics, launch strategies, Marketing, Web Development, Sales Funnels, and Technology integration.",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        )
        if hasattr(response, "error") and response.error:
            logger.error(f"Anthropic API error: {response.error}")
            raise ValueError("Error in API response")
        return response
    except Exception as e:
        logger.error(f"Error while fetching response: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")