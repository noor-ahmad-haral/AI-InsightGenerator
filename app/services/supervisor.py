from langgraph_supervisor import create_supervisor
from app.services.agents import (
    branding_agent, launch_agent, marketing_agent, webdev_agent,
    sales_agent, tech_agent, business_dev_agent, model
)

# Create Supervisor to manage business AI agents
workflow = create_supervisor(
    [branding_agent, launch_agent, marketing_agent, webdev_agent, 
     sales_agent, tech_agent, business_dev_agent],
    model=model,
    prompt=(
        "You are a supervisor managing different business service experts.\n"
        "If the query is about branding, use branding_expert.\n"
        "If the query is about launching, use launch_expert.\n"
        "If the query is about marketing, use marketing_expert.\n"
        "If the query is about web development, use webdev_expert.\n"
        "If the query is about sales, use sales_expert.\n"
        "If the query is about tech integration, use tech_expert.\n"
        "If the query is about business development, use business_dev_expert.\n"
        "if more than one expert is needed, use all of them and combine the response in good structure and format. \n"
    )
)

# Compile the workflow into an API-ready app
agent_api = workflow.compile()
