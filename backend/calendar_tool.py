from datetime import datetime, timedelta
from backend.utils import get_calendar_service
import uuid   # ✅ for unique request id

def schedule_meeting(summary, date, time):
    service = get_calendar_service()

    # -----------------------------
    # Convert date + time
    # -----------------------------
    start_dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    end_dt = start_dt + timedelta(hours=1)

    # -----------------------------
    # Event body with Google Meet
    # -----------------------------
    event_body = {
        'summary': summary,
        'start': {
            'dateTime': start_dt.isoformat(),
            'timeZone': 'Asia/Kolkata',
        },
        'end': {
            'dateTime': end_dt.isoformat(),
            'timeZone': 'Asia/Kolkata',
        },

        # ✅ THIS PART CREATES GOOGLE MEET
        'conferenceData': {
            'createRequest': {
                'requestId': str(uuid.uuid4()),  # unique id
                'conferenceSolutionKey': {
                    'type': 'hangoutsMeet'
                }
            }
        }
    }

    # -----------------------------
    # Create event with Meet link
    # -----------------------------
    event = service.events().insert(
        calendarId='primary',
        body=event_body,
        conferenceDataVersion=1   # ✅ VERY IMPORTANT
    ).execute()

    # -----------------------------
    # Extract Google Meet link
    # -----------------------------
    meet_link = None

    if 'conferenceData' in event:
        entry_points = event['conferenceData'].get('entryPoints', [])

        for entry in entry_points:
            if entry.get("entryPointType") == "video":
                meet_link = entry.get("uri")
                break

    # -----------------------------
    # Final Response
    # -----------------------------
    return f"""
 Meeting Scheduled Successfully!

 Title: {summary}
 Date: {date}
 Time: {time}

🔗 Google Meet Link:
{meet_link}
"""