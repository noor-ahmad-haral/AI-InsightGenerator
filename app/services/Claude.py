from langchain_anthropic import ChatAnthropic
from app.core.config import settings
claude = ChatAnthropic(
    model="claude-3-5-sonnet-20240620",
    temperature=0.7,
    max_tokens=500,
    max_retries=5,
    timeout=30,
    api_key=settings.anthropic_api_key
)
