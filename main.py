from fastapi import FastAPI
from app.routes.question_routes import router as question_router

app = FastAPI(title="AI Consulting API")

# Include routes
app.include_router(question_router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}