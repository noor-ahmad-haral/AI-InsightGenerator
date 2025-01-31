from fastapi import APIRouter, Form, HTTPException
from langchain_anthropic import ChatAnthropic
from langchain.memory import ConversationBufferMemory
from app.core.config import settings
from app.models.schemas import ConsultationResponse, ChatResponse
from uuid import uuid4
import logging

router = APIRouter(tags=["Consultation"])
logger = logging.getLogger(__name__)

# In-memory storage for conversations
conversation_memory = {}

claude = ChatAnthropic(
    model="claude-3-5-sonnet-20240620",
    temperature=0.7,
    max_tokens=500,
    api_key=settings.anthropic_api_key
)

def generate_consultation(business_need: str, budget: str, timeline: str) -> dict:
    session_id = str(uuid4())
    memory = ConversationBufferMemory()
    
    # Store initial consultation in memory
    consultation_prompt = f"""**Business Context**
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

    
    # Generate initial consultation
    response = claude.invoke([
        ("system", system_prompt),
        ("human", consultation_prompt)
    ])
    
    # Save conversation context
    memory.save_context(
        {"input": consultation_prompt},
        {"output": response.content}
    )
    
    # Store memory in session
    conversation_memory[session_id] = memory
    
    return {
        "session_id": session_id,
        "content": response.content,
        "metadata": {
            "model": response.response_metadata["model"],
            "tokens": dict(response.usage_metadata)
        }
    }

@router.post("/consult/", response_model=ConsultationResponse)
async def consult_endpoint(
    business_need: str = Form(..., min_length=5),
    budget: str = Form(...),
    timeline: str = Form(...)
):
    try:
        return generate_consultation(business_need, budget, timeline)
    except Exception as e:
        logger.error(f"Consultation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Consultation failed")

@router.post("/chat/", response_model=ChatResponse)
async def chat_endpoint(
    session_id: str = Form(...),
    message: str = Form(...)
):
    memory = conversation_memory.get(session_id)
    if not memory:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        # Get conversation history
        history = memory.load_memory_variables({})['history']
        
        # Create chat prompt with context
        prompt = f"""**Conversation Context**
{history}

**New Message**
{message}"""

        # Generate response
        response = claude.invoke([
            ("system", "Continue the conversation using the conversational history."),
            ("human", prompt)
        ])
        
        # Update memory
        memory.save_context({"input": message}, {"output": response.content})
        
        return {
            "answer": response.content,
            "session_id": session_id,
            "history": history
        }
        
    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Chat processing failed")