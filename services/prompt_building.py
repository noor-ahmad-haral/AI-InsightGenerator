## Contains functions to build prompts for the AI model
from typing import List
def build_insight_prompt(needs: str, budget: str, timeline: str) -> str:
    base_prompt = (
        f"Analyze the following client information to generate tailored insights:\n"
        f"- **Needs**: {needs}\n"
        f"- **Budget**: {budget}\n"
        f"- **Timeline**: {timeline}\n\n"
        f"Provide actionable recommendations based on these inputs and suggest suitable services, "
        f"such as Branding, Launch Strategies, Marketing, Web Development, Sales Funnels, or Technology Integration."
    )
    return base_prompt

def generate_follow_up_questions(needs: str, budget: str, timeline: str) -> list:
    prompt = (
        f"Based on the following client information, generate two relevant follow-up questions:\n"
        f"- **Needs**: {needs}\n"
        f"- **Budget**: {budget}\n"
        f"- **Timeline**: {timeline}\n\n"
        "The questions should help clarify the client's objectives and constraints."
    )