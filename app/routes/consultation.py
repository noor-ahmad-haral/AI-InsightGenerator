from fastapi import APIRouter, Form, HTTPException
from langchain.memory import ConversationBufferMemory
from app.models.ConsultationResponse import ConsultationResponse
from app.models.ChatResponse import ChatResponse
from app.services.Claude import claude
from uuid import uuid4
from app.core.logger import logger

router = APIRouter(tags=["Consultation"])

# In-memory storage for conversations
conversation_memory = {}

# Claude client configuration with rate limiting handling
claude = claude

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
        response = claude.invoke([
            ("system", f"Conversation History: {history}"),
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

async def generate_consultation(business_need: str, budget: str, timeline: str, session_id: str, memory: ConversationBufferMemory) -> dict:
    """Generate consultation response with memory"""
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
- Match solutions to budget and timeline constraints
- Provide implementation roadmap

3. Client Communication:
- Use clear, concise language to explain insights and recommendations to the client.
Not answer the questiosns which are other than related to our business context and ask please ask questions related to our business.
- Always use the plural tone in your responses like "we recommend" or "our analysis shows" to maintain a professional tone."""
  
    user_prompt = f"""**Business Context**
Need: {business_need}
Budget Range: {budget}
Implementation Window: {timeline}

**Response Format**
### Insight Analysis
1. Core Challenge: (Start with professional tone and response in 2 sentences)
2. Hidden Opportunity: 
3. Risk Assessment: 

 Recommended Solutions
1. [Primary Solution]: [implementation Rationale]
2. [Secondary Solution if any]: [How it will be Complementary Value]

### Next Steps
Actionable Prompts:
1. Would you like me to [specific action related to suggested solution]?
"""

    try:
        response = claude.invoke([
            ("system", system_prompt),
            ("human", user_prompt)
        ])
        
        # Store initial conversation
        memory.save_context(
            {"input": user_prompt},
            {"output": response.content}
        )
        conversation_memory[session_id] = memory
        
        return {
            "session_id": session_id,
            "content": response.content,
            "metadata": {
                "model": response.response_metadata["model"],
                "tokens": dict(response.usage_metadata)
            }
        }
        
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}")
        raise
    