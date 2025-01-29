import os
from fastapi import FastAPI, Form
from langchain_anthropic import ChatAnthropic

from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# Initialize the FastAPI application
app = FastAPI()

# Initialize the Claude model with the API key
claude = ChatAnthropic(
    model="claude-3-5-sonnet-20240620",
    temperature=0,
    max_tokens=1024,
    timeout=None,
    max_retries=2
)

@app.post("/consult/")
async def consult(
    business_need: str = Form(...),
    budget: str = Form(...),
    timeline: str = Form(...)
):
    # Define the system prompt
    system_prompt = (
        "You are a highly skilled business consultant specializing in delivering tailored digital solutions to meet client needs. Your primary goal is to deeply understand the client’s objectives, challenges, budget, and timeline, and recommend the most effective services from the following offerings Branding & Graphics, launch strategies, Marketing, Web Development, Sales Funnels, and Technology integration."
    )

    # Create the structured messages list
    messages = [
        ("system", system_prompt),
        ("human", 
         
            f"Business Need: {business_need}\n"
            f"Budget: {budget}\n"
            f"Timeline: {timeline}\n\n"
            "Recommend a suitable solution and generate two relevant follow-up questions."
        )
    ]

    # Generate response using the Claude model
    
    response = claude.invoke(messages)

    # Return the response content as a JSON object
    return {
        "recommendation": response.content,
        "metadata": {
            "model": response.response_metadata["model"],
            "usage": response.usage_metadata
        }
    }
    
