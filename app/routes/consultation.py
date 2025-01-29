from fastapi import APIRouter, Form, HTTPException
from app.schemas import ConsultationResponse
from app.services.consultation import generate_consultation

router = APIRouter(tags=["Consultation"])

@router.post("/consult/", response_model=ConsultationResponse)
async def consult_endpoint(
    business_need: str = Form(..., 
                             min_length=10,
                             example="We need to increase e-commerce sales"),
    budget: str = Form(..., 
                      pattern="^[0-9,]+ USD$",
                      example="25,000 USD"),
    timeline: str = Form(..., 
                        example="2 months")
):
    """
    Get business consultation based on:
    - Business need (minimum 10 characters)
    - Budget in USD format (e.g., "25,000 USD")
    - Implementation timeline
    """
    try:
        return generate_consultation(business_need, budget, timeline)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Consultation failed: {str(e)}"
        )