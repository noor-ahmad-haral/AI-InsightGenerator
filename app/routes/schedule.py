# from fastapi import APIRouter, HTTPException
# from models.event import EventDetails
# from services.google_calendar import create_calendar_event

# router = APIRouter()

# @router.post("/schedule")
# def schedule_event(event_details: EventDetails):
#     try:
#         calendar_link = create_calendar_event(event_details)
#         return {"message": "Appointment scheduled", "calendar_link": calendar_link}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error scheduling event: {str(e)}")
