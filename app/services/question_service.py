import json
from fastapi import UploadFile
from app.services.llm import llm
from app.services.text_extraction import extract_text_from_file  

async def generate_questions(name: str, company: str, email: str ,industry: str, business_need: str, budget: str, timeline: str, file: UploadFile = None):
    print("Form Data Received:", name, company, email, industry, business_need, budget, timeline)
    # Extract text from file if provided
    file_content = extract_text_from_file(file) if file else ""
    print(f"File processing complete. Extracted text length: {len(file_content)}")

    # System role prompt
    system_prompt = f"""You are a senior business consultant specializing in {industry}. Your task is to:
    - Ask penetrating questions that uncover hidden challenges
    - Identify strategic opportunities in {business_need}
    - Consider {budget} budget constraints and {timeline} timeline
    - Maintain a professional tone while pushing for actionable insights
    - Avoid technical jargon unless the user mentions a technical requirement"""

    # Base prompt
    base_prompt = (
        f"Generate 6 highly relevant questions tailored to the user's business context.\n\n"
        f"User Details:\n"
        f"- Name: {name}\n"
        f"- Company: {company}\n"
        f"- Industry: {industry}\n"
        f"- Business Need: {business_need}\n"
        f"- Budget: {budget}\n"
        f"- Timeline: {timeline}\n\n"
        f"Guidelines:\n"
        f"Aligned with the user's industry and business needs\n"
        f"- Not generic or overly broad\n"
        f"- Avoid technical jargon unless the user mentions a technical requirement\n"
        f"- Don't ask for personal or sensitive information\n"
        f"-Maintain a professional tone throughout the conversation\n"
        f"- Dont repeat the same question in different ways\n"
        f"-Include naturly context from the user's input to make the questions more relevant\n"
        f"- Include naturly company name in 1/6 questions\n"  
        f"- Mention business need in 3/6 questions\n"
        f"- Use budget in 1/6 questions\n"
        f"- Use timeline in 1/6 questions\n\n"
        f"Return the output in the following format:\n"
        f'{{"questions": ["Question 1?", "Question 2?", "Question 3?", "Question 4?", "Question 5?", "Question 6?"]}}'
    )

    # If file is provided, refine questions with additional data
    user_prompt = base_prompt if not file_content else (
        f"You have the initial business data:{base_prompt}\n"
        f"Additional business document data:\n{file_content}\n"
        f"Use the key points from the document to refine the questions.\n"
        f"Based on this new information, refine and improve the **6 generated questions** while ensuring they remain highly relevant."   
    )

    max_retries = 3
    for attempt in range(max_retries):
        print(f"Attempt {attempt + 1}: Sending request to LLM...")
        response = llm.invoke([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])
        print("Raw response received:", response.content)

        try:
            response_json = json.loads(response.content.strip())
            if isinstance(response_json, dict) and "questions" in response_json:
                print("Response successfully parsed. Returning generated questions.")
                return {
                    "form_data": {
                        "name": name,
                        "company": company,
                        "email": email,
                        "industry": industry,
                        "business_need": business_need,
                        "budget": budget,
                        "timeline": timeline,
                        "file_used": bool(file_content)
                    },
                    "generated_questions": response_json["questions"]
                }
        except json.JSONDecodeError:
            print(f"Attempt {attempt+1} failed: Invalid JSON, retrying...")

    print("All attempts failed. Returning fallback response.")
    return {
        "form_data": {
            "name": name,
            "company": company,
            "email": email,
            "industry": industry,
            "business_need": business_need,
            "budget": budget,
            "timeline": timeline,
            "file_used": bool(file_content)
        },
        "generated_questions": ["We couldn't generate questions at the moment. Please try again."]
    }
