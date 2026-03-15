"""
trigger_outbound_call.py
Run this script to make VideoSDK's AI agent CALL a phone number.
Usage:  C:\Python313\python.exe trigger_outbound_call.py +91XXXXXXXXXX
"""

import os, sys, json
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("VIDEOSDK_AUTH_TOKEN")
AGENT_ID = "TevrixAgent"

def create_room() -> str:
    """Step 1: Create a VideoSDK room."""
    resp = requests.post(
        "https://api.videosdk.live/v2/rooms",
        headers={"Authorization": TOKEN},
        timeout=10,
    )
    resp.raise_for_status()
    room_id = resp.json()["roomId"]
    print(f"[✓] Room created: {room_id}")
    return room_id

def initiate_outbound_call(room_id: str, to_number: str) -> dict:
    """Step 2: Tell VideoSDK to call the phone number via the SIP trunk."""
    from_number = os.getenv("TWILIO_PHONE_NUMBER", "+19402455993").replace(" ", "")
    payload = {
        "roomId": room_id,
        "sipCallTo": to_number,    # phone number to call e.g. "+919999999999"
        "sipCallFrom": from_number, # caller ID shown on recipient's phone
        "gatewayId": "bc9f1294-3af2-4b12-bd70-065a384a8d81",  # Tevrix_Twilio_Outbound
        "agentId": AGENT_ID,
    }
    resp = requests.post(
        "https://api.videosdk.live/v2/sip/call",
        headers={
            "Authorization": TOKEN,
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=15,
    )
    print(f"[API] Status: {resp.status_code}")
    print(f"[API] Response: {json.dumps(resp.json(), indent=2)}")
    resp.raise_for_status()
    return resp.json()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: C:\\Python313\\python.exe trigger_outbound_call.py +91XXXXXXXXXX")
        sys.exit(1)

    to_number = sys.argv[1]
    print(f"\n>>> Triggering outbound call to: {to_number}\n")

    room_id = create_room()
    result = initiate_outbound_call(room_id, to_number)
    print("\n[✓] Call initiated! Your phone should ring shortly.")
