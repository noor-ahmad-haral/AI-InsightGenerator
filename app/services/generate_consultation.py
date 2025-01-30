from langchain_anthropic import ChatAnthropic
from app.core.config import settings
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

claude = ChatAnthropic(
    model="claude-3-5-sonnet-20240620",
    temperature=0.7,
    max_tokens=500,
    api_key=settings.anthropic_api_key
)

def generate_consultation(business_need: str, budget: str, timeline: str) -> dict:
    system_prompt = """You are a highly skilled business consultant specializing in delivering tailored digital solutions.Follow this framework:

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
- Use clear, concise language to explain insights and recommendations to the client. Not answer the questiosns which are other than related to our business context and ask please ask questions related to our business.
"""

    user_prompt = f"""**Business Context**
Need: {business_need}
Budget Range: {budget}
Implementation Window: {timeline}

**Response Format**
### Insight Analysis
1. Core Challenge: 
2. Hidden Opportunity:
3. Risk Assessment:

### Recommended Solutions
[Priority Order] 
1. [Primary Solution]: Implementation Rationale
2. [Secondary Solution]: Complementary Value

### Next Steps
Actionable Prompts:
1. Would you like me to [specific action related to suggested solution]?

"""
# log the prompts with the business context
    print ("----------------INPUT-------------------")
    logger.info(user_prompt)
    print("-----------------------------------------")

    response = claude.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])
    
    # log the response
    print("----------------Output--------------------")
    logger.info(response.content)

    return {
        "content": response.content, 
        "metadata": {
            "model": response.response_metadata["model"],
            "tokens": dict(response.usage_metadata)}
        
    }