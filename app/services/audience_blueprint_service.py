import json
from fastapi import UploadFile
from app.services.llm import llm
from app.services.text_extraction import extract_text_from_file
from app.services.pdf_generator import generate_pdf
from fastapi.responses import JSONResponse

async def generate_audience_blueprint(name: str, company: str, email: str, industry: str, business_need: str, budget: str, timeline: str, file: UploadFile = None):
    print("Form Data Received:", name, company, email, industry, business_need, budget, timeline)
    
    company_solutions = """
        **Our Solutions Overview:**
        - **Digital DOJO M.A.P.P.ing Framework**: Streamline, automate, and integrate your marketing and sales systems to scale from the ground up.
        - **Instant Accelerators**: A strategic growth program offering live mentorship and conversion-boosting tactics for established online entrepreneurs.
        - **Transforming Profit**: A comprehensive strategy to reinvent your profit model by realigning your business fundamentals for sustainable growth.
        - **FORMULA7**: A proven seven-step holistic process for building high-converting, revenue-generating sales funnels that stand out in the market.
        - **Launch Accelerator**: A custom product launch program designed to build, execute, and optimize your launch strategy for maximum impact.
        - **Intelligent Web Academy**: A training platform dedicated to educating and empowering clients with cutting-edge digital marketing insights and strategies.
        - **YOGANIQUE**: We begin with a central focus on evolving the Entrepreneur within while simultaneously assisting you in learning how to implement holistic wellness practices to fortify and anchor results. These can include how you experience nature and its elements to provide self-healing opportunities, connect with healers and nutritionists that can assist you in REAL-time, and join with others to explore what it means to have balance in your life.
       """
    
    # Extract text from file if provided
    file_content = extract_text_from_file(file) if file else ""
    print(f"File processing complete. Extracted text length: {len(file_content)}")
    
    # Base prompt for LLM input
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

    # ---- CALL 1: Business Needs & Audience Blueprint ----
    system_prompt_1 = f"""
    You are ENFUSIONIZER, a top-tier business consultant AI specializing in {industry}. Your task is to generate the first part of an 'Audience Blueprint & Strategy' for {company}. Use structured details and ensure depth in analysis.

    ## Sections to Generate:
    ## Introduction:
     Welcome to the comprehensive Audience Blueprint & Strategy for {company}. This document is designed to provide a detailed analysis and actionable strategies tailored to your business needs in the {industry} industry. Add a comprehensive and detailed overview of report and its outcomes.
     
    1. *Business Needs Analysis*
        Description:
        This section provides an overview of {company}'s business needs and objectives.
       - Client Business Overview (Name, Company, Industry, Core Needs)
       - Business Objectives & Goals
       - Current Challenges & Pain Points 
       
    2. *Audience Blueprint* details in 3000 words
        Description:
        This section outlines the target audience, customer behavior, and market segmentation to help {company} effectively reach and engage its ideal customers.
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
            - Customer Touchpoints & Engagement Strategies
            - Customer Feedback & Improvement Strategies
            - Customer Retention & Loyalty Strategies
    """
    
    print("Sending request to LLM for Part 1...")
    response_1 = llm.invoke([
        {"role": "system", "content": system_prompt_1},
        {"role": "user", "content": user_prompt}
    ])
    print("LLM response for Part 1 received.")

    # ---- CALL 2: Strategic Roadmap & Budget Allocation ----
    system_prompt_2 = f"""
    You are ENFUSIONIZER, a top-tier business consultant AI specializing in {industry}. Generate the second part of the 'Audience Blueprint & Strategy' for {company}.

    ## Sections to Generate:
        3. *Strategic Roadmap (Implementation Plan)* details in 3000 words
        Description:
        This section outlines a strategic roadmap for implementing the audience blueprint and achieving business objectives.
       - Phased execution plan with key milestones
       - Actionable Recommendations from these solutions{company_solutions}
       - Outcome Potentials: Best Case, Most Likely, Worst Case
       - Risk Assessment & Mitigation Strategies
       - Pro Tips 
    
    4. *Budget Allocation Strategy* details in 3000 words
        Description:
        Explain this section outlines how to allocate the {budget} budget effectively to maximize ROI.
       - Recommended allocation of the {budget} budget with comprehensive breakdown
       - Cost-effective strategies for maximizing ROI
       - Budget tracking and reporting
       - Budget optimization strategies
       - Budget contingency planning
    """
    
    print("Sending request to LLM for Part 2...")
    response_2 = llm.invoke([
        {"role": "system", "content": system_prompt_2},
        {"role": "user", "content": user_prompt}
    ])
    print("LLM response for Part 2 received.")

    # ---- CALL 3: Timeline, Milestones & KPIs ----
    system_prompt_3 = f"""
    You are ENFUSIONIZER, a top-tier business consultant AI specializing in {industry}. Generate the final part of the 'Audience Blueprint & Strategy' for {company}.

    ## Sections to Generate:
    5. *Timeline & Milestones* details in 3000 words
        Description:
        This section provides a projected timeline with key milestones for {company} strategy implementation.
       - Projected completion timeline ({timeline}) with key milestones
         - Regular check-ins and progress updates
         - Timeline adjustments and flexibility
         - Risk management and mitigation strategies
          
    6. *KPIs & Measurement Metrics* details in 3000 words
        Description:
        This section defines key performance indicators (KPIs) to measure the success of the strategy.
       - Key performance indicators to measure success and effectiveness
         - Regular reporting and analysis
         - Continuous improvement strategies
    Make sure the blueprint is data-driven, actionable, and aligned with {company}'s goals.
    """

    print("Sending request to LLM for Part 3...")
    response_3 = llm.invoke([
        {"role": "system", "content": system_prompt_3},
        {"role": "user", "content": user_prompt}
    ])
    print("LLM response for Part 3 received.")

    # Combine all responses
    # full_audience_blueprint = f"{response_1.content}\n\n{response_2.content}\n\n{response_3.content}"
    full_audience_blueprint = "\n\n".join([response_1.content, response_2.content, response_3.content])
    
    # Generate PDF and save it
    pdf_path = generate_pdf(full_audience_blueprint, company)
    print("PDF generated and saved at:", pdf_path)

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
        "audience_blueprint": full_audience_blueprint,
        "pdf_path": pdf_path
    }
