from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.question_routes import router as question_router
from app.routes.agent_routes import router as agent_router
from app.routes.audience_blueprint_routes import router as audience_blueprint_router


app = FastAPI(title="AI Consulting API With Agents")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

# Include the question routes
app.include_router(question_router)
# Include the agent routes
app.include_router(agent_router)
# Include the audience blueprint routes
app.include_router(audience_blueprint_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy",
            "message": "AI Insight-Generator is up and running!"
            }
