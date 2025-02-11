# import os
# import pickle
# from datetime import datetime
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from googleapiclient.discovery import build
# from dotenv import load_dotenv
# from models.event import EventDetails

# # Load environment variables
# load_dotenv()

# SCOPES = ['https://www.googleapis.com/auth/calendar']

# # Authenticate and get Google Calendar service
# def get_google_calendar_service():
#     creds = None
#     if os.path.exists('token.pickle'):
#         with open('token.pickle', 'rb') as token:
#             creds = pickle.load(token)
    
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
#             creds = flow.run_local_server(port=0)
        
#         with open('token.pickle', 'wb') as token:
#             pickle.dump(creds, token)

#     return build('calendar', 'v3', credentials=creds)

# # Function to create an event
# def create_calendar_event(details: EventDetails):
#     service = get_google_calendar_service()
#     event_time = datetime.strptime(details.datetime, '%Y-%m-%d %H:%M')

#     event = {
#         'summary': f"Consultation with {details.name} - {details.service}",
#         'location': details.location,
#         'description': f"Service Type: {details.service}\nClient Email: {details.email}",
#         'start': {'dateTime': event_time.isoformat(), 'timeZone': 'Asia/Kolkata'},
#         'end': {'dateTime': (event_time.replace(hour=event_time.hour + 1)).isoformat(), 'timeZone': 'Asia/Kolkata'},
#         'attendees': [{'email': details.email}],
#         'reminders': {'useDefault': False, 'overrides': [
#             {'method': 'email', 'minutes': 1440},  # 1 day before
#             {'method': 'popup', 'minutes': 30}  # 30 minutes before
#         ]}
#     }
    
#     event = service.events().insert(calendarId='primary', body=event, sendUpdates='all').execute()
#     return event.get('htmlLink')
