import os
import json
from datetime import datetime
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.calendar_tool import schedule_meeting

llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

# -----------------------------
# Extract meeting details
# -----------------------------
def extract_details(query):
    from datetime import datetime
    import re

    today = datetime.now().strftime("%Y-%m-%d")

    prompt = f"""
    You are a smart assistant that extracts meeting details.

    Today's date is: {today}

    Rules:
    - Convert "tomorrow" to actual date
    - Convert time to 24-hour format
    - Return ONLY raw JSON (no markdown)

    Query: {query}

    JSON:
    {{
        "person": "",
        "date": "",
        "time": ""
    }}
    """

    response = llm.invoke(prompt)

    content = response.content

    # ✅ FIX: handle list output
    if isinstance(content, list):
        content = content[0].get("text", "")

    content = content.strip()

    # ✅ remove markdown if present
    content = re.sub(r"```json\s*", "", content, flags=re.IGNORECASE)
    content = re.sub(r"```", "", content).strip()

    try:
        return json.loads(content)
    except Exception as e:
        print("JSON ERROR:", content)
        return None

# -----------------------------
# Main handler
# -----------------------------
def handle_query(query):
    if "meeting" in query.lower():

        details = extract_details(query)

        if not details:
            return " Could not understand meeting details"

        person = details.get("person")
        date = details.get("date")
        time = details.get("time")

        if not person or not date or not time:
            return " Missing meeting info"

        summary = f"Meeting with {person}"

        return schedule_meeting(summary, date, time)

    return "Ask me to schedule a meeting!"