from fastapi import FastAPI
from app.routes.consultation import router as consultation_router
# from app.routes.schedule import router as schedule_router # Under Development
from app.core.config import settings

app = FastAPI(
    title="AI Insight-Generator",
    description="AI-powered business consultation service using OpenAI's GPT-4o model",
)
app.include_router(consultation_router)
# app.include_router(schedule_router)

@app.get("/")
async def health_check():
    return {"status": "healthy",
            "message": "AI Insight-Generator is up and running!"
            }
