from langchain_anthropic import ChatAnthropic
from app.config import settings

claude = ChatAnthropic(
    model="claude-3-5-sonnet-20240620",
    temperature=0.7,
    max_tokens=500,
    api_key=settings.anthropic_api_key
)

def generate_consultation(business_need: str, budget: str, timeline: str) -> dict:
    system_prompt = """You are a highly skilled business consultant specializing in delivering tailored digital solutions. Follow this framework:

1. Insight Generation:
- Analyze the business need's underlying challenges
- Identify hidden opportunities in budget/timeline
- Assess risk factors and market alignment
- Consider cross-domain synergies

2. Solution Recommendation:
- MUST choose from these services only:
  * Branding & Graphics
  * Launch Strategies
  * Marketing Automation
  * Web Development
  * Sales Funnels
  * Technology Integration
- Match solutions to budget and timeline constraints
- Provide implementation roadmap

3. AI Action Prompts:
- Generate 2 actionable follow-up options that I can immediately perform for the client
- Focus on concrete analyses or planning tasks
- Use active voice and specific deliverables"""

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
1. Would you like me to [specific AI action]?
2. Should I [concrete analysis/planning task]?"""

    response = claude.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])

    content = response.content.split("### ")
    return {
        "insights": content[1].strip() if len(content) > 1 else "",
        "solutions": content[2].strip() if len(content) > 2 else "",
        "actionable_prompts": content[3].strip() if len(content) > 3 else "",
        "metadata": {
            "model": response.response_metadata["model"],
            "tokens": dict(response.usage_metadata)
        }
    }