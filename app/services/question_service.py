# import json
# from fastapi import APIRouter, Form
# from app.services.llm import llm

# async def generate_questions(name: str, company: str, industry: str, business_need: str, budget: str, timeline: str):
#     #Print form data
#     print("Form Data Received:", name, company, industry, business_need, budget, timeline)

#     # Construct the prompt
#     prompt = f"""
#     Generate 6 highly relevant and personalized questions tailored to the user's specific business context. 
#     Ensure that the questions are:
#     - Aligned with the user's industry and business needs
#     - Focused on uncovering deep insights and challenges
#     - Not generic or overly broad
#     - Not simple yes/no questions
#     - Thought-provoking and insightful
#     - Actionable, helping the user refine their strategies
#     - Not technical unless the user explicitly states a      technical requirement
#     - Don't ask for personal or sensitive information
#     - Maintain a professional tone throughout the conversation
#     - Dont repeat the same question in different ways
#     - Include context from the user's input to make the questions more relevant
#     - use the company name in 1/6 question
#     - use the business need in 3/6 questions
#     - use the budget in 1/6 question
#     - use the timeline in 1/6 question
    
#     User Details:
#     Name: {name}
#     Company: {company}
#     Industry: {industry}
#     Business Need: {business_need}
#     Budget: {budget}
#     Timeline: {timeline}
    
#     Return the output in the following format:
#     {{
#         "questions": [
#             "Question 1?",
#             "Question 2?",
#             "Question 3?",
#             "Question 4?",
#             "Question 5?",
#             "Question 6?"
#         ]
#     }}
#     """

#     # Get response from LLM
#     response = llm.invoke([
#         {
#         "role": "system",
#         "content": f"""You are a senior business consultant specializing in {industry}. Your task is to:
#         - Ask penetrating questions that uncover hidden challenges
#         - Identify strategic opportunities in {business_need}
#         - Consider {budget} budget constraints and {timeline} timeline
#         - Maintain professional tone while pushing for actionable insights
#         - Avoid technical jargon unless the user mentions a technical requirement
#         """
#     },
#         {
#             "role": "user",
#             "content": prompt
#         }
#     ])

#     try:
#         response_json = json.loads(response.content.strip())
#         generated_questions = response_json.get("questions", [])
#     except json.JSONDecodeError:
#         generated_questions = ["Error: Invalid JSON response from LLM"]

#     return {
#         "form_data": {
#             "name": name,
#             "company": company,
#             "industry": industry,
#             "business_need": business_need,
#             "budget": budget,
#             "timeline": timeline
#         },
#         "generated_questions": generated_questions
#     }
    
import json
from fastapi import APIRouter, Form
from app.services.llm import llm


async def generate_questions(name: str, company: str, industry: str, business_need: str, budget: str, timeline: str):
    print("Form Data Received:", name, company, industry, business_need, budget, timeline)

    prompt = f"""
    Generate 6 highly relevant and personalized questions tailored to the user's specific business context. 
    Ensure that the questions are:
    - Aligned with the user's industry and business needs
    - Focused on uncovering deep insights and challenges
    - Not generic or overly broad
    - Not simple yes/no questions
    - Thought-provoking and insightful
    - Actionable, helping the user refine their strategies
    - Not technical unless the user explicitly states a technical requirement
    - Don't ask for personal or sensitive information
    - Maintain a professional tone throughout the conversation
    - Don't repeat the same question in different ways
    - Use the company name in 1/6 questions
    - Use the business need in 3/6 questions
    - Use the budget in 1/6 questions
    - Use the timeline in 1/6 questions
    - These questions are being asked to help you refine your strategy and gain deeper clarity.

    User Details:
    Name: {name}
    Company: {company}
    Industry: {industry}
    Business Need: {business_need}
    Budget: {budget}
    Timeline: {timeline}

    Return the output in the following JSON format:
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

    system_prompt = f"""
    You are a senior business consultant with deep expertise in {industry}. Your role is to analyze the user's business and needs, providing strategic insights and goal-oriented recommendations. 

    Your approach should:
    - Conduct a high-level analysis of the user's business need, identifying hidden challenges and opportunities.
    - Provide clear, actionable insights that align with the user's industry and business objectives.
    - Frame your questions in a way that helps refine the user's strategy, ensuring they gain deeper clarity.
    - Consider {budget} budget constraints and {timeline} timeline while making recommendations.
    - Maintain a professional yet engaging tone, adapting to the user's level of expertise.
    - Avoid technical jargon unless the user specifically mentions a technical requirement.
    - Challenge assumptions where necessary, guiding the user toward better decision-making.

    Your responses should be structured, insightful, and focused on driving meaningful business impact.
    """

    max_retries = 3  
    attempts = 0  

    while attempts < max_retries:
        response = llm.invoke([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ])

        try:
            response_json = json.loads(response.content.strip())

            # If valid JSON with "questions" list, return response
            if "questions" in response_json and isinstance(response_json["questions"], list):
                return {
                    "form_data": {
                        "name": name,
                        "company": company,
                        "industry": industry,
                        "business_need": business_need,
                        "budget": budget,
                        "timeline": timeline
                    },
                    "generated_questions": response_json["questions"]
                }

        except json.JSONDecodeError:
            print(f"Attempt {attempts+1} failed: Invalid JSON, retrying...")

        attempts += 1  

    # Only return an error if all attempts fail
    return {
        "form_data": {
            "name": name,
            "company": company,
            "industry": industry,
            "business_need": business_need,
            "budget": budget,
            "timeline": timeline
        },
        "generated_questions": [
            "We couldn't generate questions at the moment. Please try again."
        ]
    }
