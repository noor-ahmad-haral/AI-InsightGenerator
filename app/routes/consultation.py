from fastapi import APIRouter, Form, HTTPException
from langchain.memory import ConversationBufferMemory
from app.models.ConsultationResponse import ConsultationResponse
from app.models.ChatResponse import ChatResponse
from app.services.llm import llm
from uuid import uuid4
from app.core.logger import logger

router = APIRouter(tags=["Consultation"])

# In-memory storage for conversations
conversation_memory = {}

@router.post("/consult/", response_model=ConsultationResponse)
async def consult_endpoint(
    business_need: str = Form(..., min_length=5),
    budget: str = Form(...),
    timeline: str = Form(...)
):
    """Generate initial business consultation"""
    try:
        session_id = str(uuid4())
        memory = ConversationBufferMemory()
        
        # Generate consultation response
        consultation_data = await generate_consultation(
            business_need, 
            budget, 
            timeline,
            session_id,
            memory
        )
        
        return consultation_data
        
    except Exception as e:
        logger.error(f"Consultation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Consultation failed")

@router.post("/chat/", response_model=ChatResponse)
async def chat_endpoint(
    session_id: str = Form(...),
    message: str = Form(...)
):
    """Continue conversation with consultation context"""
    memory = conversation_memory.get(session_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        # Get conversation history
        history = memory.load_memory_variables({})['history']
        
        # Generate response with context
        response = llm.invoke([
    ("system", f"""You are a confident business consultant for a digital solutions agency. Use this strategic framework:

1. Insight Generation:
- Analyze the business challenge's root causes
- Identify opportunities in budget/timeline constraints

2. Solution Recommendation:
- Select ONLY from these services:
  * Branding & Graphics
  * Launch Strategies
  * Marketing Automation
  * Web Development
  * Sales Funnels
  * Technology Integration
  * AI Development and Solutions
- Match solutions to client constraints

Conversation Context: {history}

Response Protocol:
1. Lead with solutions, not apologies
2. Use confident collective language ("We recommend", "Our approach")
3. Maintain professional assertiveness
4. When clarification needed, ask direct questions:
   "Which aspect of [topic] should we focus on?"
   "Help us prioritize between [option A] and [option B]"
5. Structure responses with:
   - Key recommendation first
   - Supporting rationale
   - Next step options
6. Use positive framing:
   Instead of "We can't do X" → "We achieve X through Y"
   Instead of "Sorry for confusion" → "Let's clarify"
7. Keep responses under 150 words
8. Always ensure business ethics compliance"""),
    ("human", message)
])
        
        # Update memory
        memory.save_context({"input": message}, {"output": response.content})
        
        return {
            "answer": response.content,
            "session_id": session_id,
            "history": response.content
        }
        
    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Chat processing failed")

import re

async def extract_actions(content: str) -> dict:
    """Extract exactly two action questions from response content"""
    actions = {"action1": "", "action2": ""}
    
    # Method 1: Structured extraction using delimiters
    if "---ACTIONS---" in content:
        action_block = content.split("---ACTIONS---")[-1]
        questions = [q.strip() for q in action_block.split('\n') if q.strip()][:2]
        for i, q in enumerate(questions):
            if q and q[-1] != '?':
                q += '?'
            actions[f"action{i+1}"] = q
    
    # Method 2: Find last two questions in content
    if not actions["action1"]:
        questions = [q.strip() + '?' for q in content.split('?')[:-1]][-2:]
        action_verbs = r'(proceed|develop|create|implement|schedule|explore|launch|build|prepare|start)'
        filtered = [q for q in questions if re.search(action_verbs, q, re.I)][:2]
        for i, q in enumerate(filtered):
            actions[f"action{i+1}"] = q

    # Fallback defaults
    defaults = [
        "Would you like us to prepare a detailed implementation plan?",
        "Should we schedule a follow-up consultation?"
    ]
    actions["action1"] = actions["action1"] or defaults[0]
    actions["action2"] = actions["action2"] or defaults[1]

    return actions

async def generate_consultation(business_need: str, budget: str, timeline: str, session_id: str, memory: ConversationBufferMemory) -> dict:
    """Generate consultation response with structured actions"""
    system_prompt = """You are a highly skilled business consultant and solutions provider agency specializing in delivering tailored digital solutions.Follow this framework:

1. Insight Generation:
- Analyze the business need's underlying challenges
- Identify hidden opportunities in budget/timeline

2. Solution Recommendation:
- MUST choose from these services only :
  * Branding & Graphics
  * Launch Strategies
  * Marketing Automation
  * Web Development
  * Sales Funnels
  * Technology Integration
  * AI Implementation and Solutions
- Match solutions to budget and timeline constraints

3. Client Communication:
- Use clear, concise language to explain insights and recommendations to the client.
Not answer the questiosns which are other than related to our business context and ask please ask questions related to our business.
- Always use the plural tone in your responses like "we recommend" or "our analysis shows" to maintain a professional tone.
    2. End with exactly 2 action questions prefixed by '---ACTIONS---'
    3. Phrase actions as:
        "Would you like us to [specific action]?"
        "Should we proceed with [specific action]?"
    4. Don't return the questions in bullit points.
4. Don't provide the insights and recommendations which business are against business ethics.
    """
  
    user_prompt = f"""**Business Context**
Need: {business_need}
Budget Range: {budget}
Implementation Window: {timeline}

**Required Structure**
1. Insight Analysis:
   - Core Challenge (Start with professional tone and response in 2 sentences)
   - Hidden Opportunity
   - Risk Assessment

2. Recommended Solutions:
   - [Primary Solution from List]:(how it will address the core challenge)
   - [Secondary Solution if any from provided list]: [How it will be Complementary Value]


3. Action Questions:
---ACTIONS---
 [Action related to primary solution]
 [Action related to complementary solution]"""
 
 # log the user prompt
    logger.info(f"User prompt: {user_prompt}")
    

    try:
        response = llm.invoke([
            ("system", system_prompt),
            ("human", user_prompt)
        ])
        
        # Process response
        content = response.content
        
        # log the response
        logger.info(f"Generated consultation: {content}")
        
        # Extract action questions
        actions = await extract_actions(content)
        
        # Log extracted actions
        logger.info(f"Extracted actions: {actions}")
        
        # Clean content from action block
        clean_content = content.split("---ACTIONS---")[0].strip()
        clean_content = re.sub(r'\n{3,}', '\n\n', clean_content)

        # Store conversation
        memory.save_context(
            {"input": user_prompt},
            {"output": clean_content}
        )
        conversation_memory[session_id] = memory
        
        logger.info(f"Raw LLM response: {response}")

        return {
            "session_id": session_id,
            "content": clean_content,
            "actions": actions,
            "metadata": {
            "model": response.response_metadata.get("model", "openai-gpt"),
            "tokens": dict(response.usage_metadata) if hasattr(response, "usage_metadata") else {}
            }
        }
        
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}")
        raise