import yaml
from twilio.rest import Client
import sys
import requests

def test_sms():
    print("Loading config...")
    try:
        with open("configs/config.yaml", "r") as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"Failed to load config: {e}")
        return

    sms_config = config.get("alerts", {}).get("sms", {})
    if not sms_config.get("enabled"):
        print("SMS is NOT enabled in config.yaml! Please set enabled: true")
        return

    sid = sms_config.get("twilio_account_sid")
    token = sms_config.get("twilio_auth_token")
    from_num = sms_config.get("twilio_phone_number")
    to_nums = sms_config.get("destination_phone_numbers", [])
    if isinstance(to_nums, str):
        to_nums = [to_nums]

    print(f"Initializing Twilio Client...")
    print(f"Sending from: {from_num}")
    print(f"Sending to: {to_nums}")
    
    print("Fetching location based on config...")
    location_url = "Location Unavailable"
    
    loc_config = config.get("alerts", {}).get("location", {})
    if loc_config.get("method") == "static":
        lat = loc_config.get("static_lat", "0.0")
        lng = loc_config.get("static_lng", "0.0")
        location_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
        print(f"Using Static Location: {location_url}")
    else:
        try:
            response = requests.get('https://ipinfo.io/json', timeout=5)
            data = response.json()
            loc = data.get('loc')
            if loc:
                lat, lng = loc.split(',')
                location_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
                print(f"Location found via IP: {location_url}")
            else:
                print("Location 'loc' field not found in ipinfo response.")
        except Exception as e:
            print(f"Failed to fetch location from ipinfo: {e}")

    try:
        client = Client(sid, token)
        
        full_message = "SOS SECURITY ALERT: High-risk violent activity detected!\nRisk Score: 0.99"
        full_message += f"\nLocation: {location_url}"
        
        for to_num in to_nums:
            if "YOUR_SECOND_NUMBER" in to_num:
                print(f"Skipping placeholder number: {to_num}")
                continue
            msg = client.messages.create(
                body=full_message,
                from_=from_num,
                to=to_num
            )
            print(f"\n✅ SUCCESS! SOS Location Message dispatched to {to_num}! SID: {msg.sid}")
        print("Check your phones! You should receive the messages momentarily.")
    except Exception as e:
        print(f"\n❌ FAILED to send SMS. Error details:")
        print(f"{e}")
        print("\nPlease verify your Twilio credentials and phone numbers.")

if __name__ == "__main__":
    test_sms()
