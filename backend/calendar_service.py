from google.oauth2 import service_account
from googleapiclient.discovery import build
import datetime
import os
from backend.config import GOOGLE_SERVICE_ACCOUNT_FILE

SCOPES = ['https://www.googleapis.com/auth/calendar']

def create_event(user_email, doctor, slot):
    """
    Create a calendar event. If Google credentials are available, use Google Calendar.
    Otherwise, just log the event (fallback mode).
    """
    try:
        # Construct the correct path to google_credentials.json
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cred_path = os.path.join(base_path, 'credentials', 'google_credentials.json')
        
        # Only attempt Google Calendar if credentials file exists
        if not os.path.exists(cred_path):
            raise FileNotFoundError(f"Google credentials file not found at: {cred_path}\nPlease add google_credentials.json to the credentials/ folder")
        
        print(f"[DEBUG] Loading Google credentials from: {cred_path}")
        creds = service_account.Credentials.from_service_account_file(
            cred_path,
            scopes=SCOPES
        )
        print(f"[INFO] Google credentials loaded successfully")

        service = build("calendar", "v3", credentials=creds)

        # Parse the slot datetime (format: "YYYY-MM-DD HH:MM")
        try:
            slot_datetime = datetime.datetime.strptime(slot, '%Y-%m-%d %H:%M')
        except ValueError as parse_err:
            print(f"[ERROR] Could not parse slot datetime '{slot}': {parse_err}")
            raise
        
        # Add UTC timezone for consistency
        slot_datetime = slot_datetime.replace(tzinfo=datetime.timezone.utc)
        end_datetime = slot_datetime + datetime.timedelta(minutes=30)

        event = {
            'summary': f"Appointment with {doctor['name']}",
            'description': f"Specialization: {doctor['specialization']}",
            'start': {'dateTime': slot_datetime.isoformat()},
            'end': {'dateTime': end_datetime.isoformat()},
            'attendees': [{'email': user_email}],
        }

        # Use user's email as calendar ID to add event to their calendar
        # The service account must have 'Editor' access to this user's calendar
        calendar_id = user_email
        print(f"[DEBUG] Attempting to add event to calendar: {calendar_id}")
        
        service.events().insert(calendarId=calendar_id, body=event).execute()
        print(f"[SUCCESS] Calendar event created successfully for {user_email}")
        
    except FileNotFoundError as e:
        # Fallback: just log the event (no actual Google Calendar integration)
        print(f"[WARNING] Google credentials not found: {e}")
        print(f"[FALLBACK] Event details logged (not added to Google Calendar):")
        print(f"  - User: {user_email}")
        print(f"  - Doctor: {doctor['name']} ({doctor['specialization']})")
        print(f"  - Time: {slot}")
    except Exception as e:
        # Other errors (invalid credentials, API issues, etc.)
        print(f"[ERROR] Could not create Google Calendar event: {e}")
        print(f"[ERROR] Error type: {type(e).__name__}")
        print(f"[FALLBACK] Event details logged (not added to Google Calendar):")
        print(f"  - User: {user_email}")
        print(f"  - Doctor: {doctor['name']} ({doctor['specialization']})")
        print(f"  - Time: {slot}")
        print(f"\n" + "="*60)
        print(f"TROUBLESHOOTING GOOGLE CALENDAR INTEGRATION:")
        print(f"="*60)
        print(f"1. ✓ Ensure google_credentials.json is in credentials/ folder")
        print(f"2. ✓ Verify the JSON file is a valid Google Service Account key")
        print(f"3. ✓ Google Calendar API must be enabled in Google Cloud Console")
        print(f"4. ✓ IMPORTANT: Share your calendar with the service account:")
        print(f"      - Find service account email in google_credentials.json")
        print(f"      - Go to Google Calendar Settings")
        print(f"      - Share with: {user_email} (your calendar)")
        print(f"      - Give the service account 'Editor' access")
        print(f"5. ✓ Calendar ID being used: {user_email}")
        print(f"="*60)
