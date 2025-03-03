import json
from fastapi import UploadFile
from app.services.llm import llm
from app.services.text_extraction import extract_text_from_file
from app.services.pdf_generator import generate_pdf
from fastapi.responses import JSONResponse

async def generate_audience_blueprint(name: str, company: str, email: str, industry: str, business_need: str, budget: str, timeline: str, file: UploadFile = None):
    print("Form Data Received:", name, company, email, industry, business_need, budget, timeline)
    
    # Extract text from file if provided
    file_content = extract_text_from_file(file) if file else ""
    print(f"File processing complete. Extracted text length: {len(file_content)}")
    
    # System role prompt
    system_prompt = f"""
    You are an AI business consultant specializing in {industry}. Your task is to generate a structured 'Audience Blueprint & Strategy for {company}' based on the provided business details. 
    Ensure the response follows this structured format and ensure details in each section:
    
    1. **Business Needs Analysis**
       - Client Business Overview (Name, Company, Industry, Core Needs)
    2. **Audience Blueprint** details in 3000 words
       - Target Audience Analysis (Ideal Customers, Key Decision-Makers, Pain Points, Motivations)
       - Customer Behavior Patterns & Segmentation
       - Ideal Client Persona (Demographics & Psychographics)
       - Preferred Communication Channels
       - Market Segmentation & Growth Potential
         - Primary & Secondary Target Markets
           •Primary Target Market: 
           •Secondary Target Market:
        - Competitive Positioning & Value Proposition
         - Unique Selling Proposition (USP)
            - Differentiation from Competitors
            - Brand Positioning Statement
            - Brand Voice & Messaging Guidelines
            - Customer Journey Mapping 
    3. **Strategic Roadmap (Implementation Plan)** details in 3000 words
       - Phased execution plan with key milestones 
       - Don't add any dates, just the phases
       - Key activities for each phase
    4. **KPIs & Measurement Metrics** details in 3000 words
       - Key performance indicators to measure success and effectiveness
         - Regular reporting and analysis
         
    Always ensure proper markdown formatting.
    - Use headings, bullet points, and tables where appropriate.
    Do **NOT** include any additional summary, conclusion, or closing statements at the end of the response. 
    Do **NOT** generate a final paragraph summarizing the document or reinforcing positioning. 
    Strictly follow the structured format and end after the last section.
    """
    
    # Base user prompt
    base_prompt = (
        f"Generate a detailed 'Audience Blueprint & Strategy' tailored for {company}.\n\n"
        f"User Details:\n"
        f"- Name: {name}\n"
        f"- Company: {company}\n"
        f"- Industry: {industry}\n"
        f"- Business Need: {business_need}\n"
        f"- Budget: {budget}\n"
        f"- Timeline: {timeline}\n\n"
        f"Follow the structured format outlined in the system prompt."
    )
    
    # If file is provided, refine blueprint with additional data
    user_prompt = base_prompt if not file_content else (
        f"You have the initial business data:{base_prompt}\n"
        f"Additional business document data:\n{file_content}\n"
        f"Use the key points from the document to refine and improve the generated Audience Blueprint & Strategy Template."
    )
    
    print("Sending request to LLM...")
    response = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ])
    print("LLM response received:", response.content)
    
    # Generate PDF and save it locally
    pdf_path = generate_pdf(response.content, company)
    print("PDF generated and saved at:", pdf_path)
    
    # Return the response and the generated PDF path
    # return JSONResponse(
    #     content={"pdf_path": pdf_path},
    #     status_code=200
    # )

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
        "audience_blueprint": response.content
    }
