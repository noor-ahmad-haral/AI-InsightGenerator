from fastapi import FastAPI
from app.routes.consultation import router as consultation_router
from app.core.config import settings

app = FastAPI(
    title="AI Insight-Generator",
    description="AI-powered business consultation service using Claude-3"
)
app.include_router(consultation_router, prefix="/api/v1")

@app.get("/")
async def health_check():
    return {"status": "healthy",
            "message":"AI Insight-Generator is up and running!"
            }
