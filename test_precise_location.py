import subprocess
import requests
import json
import re

def get_wifi_networks():
    wifi_data = []
    try:
        result = subprocess.run(['netsh', 'wlan', 'show', 'networks', 'mode=bssid'], capture_output=True, text=True)
        output = result.stdout
        
        current_ssid = None
        for line in output.split('\n'):
            line = line.strip()
            if line.startswith('SSID'):
                current_ssid = line.split(':')[1].strip()
            elif line.startswith('BSSID'):
                bssid = line.split(':', 1)[1].strip()
                wifi_data.append({'macAddress': bssid})
            elif line.startswith('Signal'):
                signal = line.split(':')[1].strip().replace('%', '')
                if wifi_data:
                    dbm = (int(signal) / 2) - 100
                    wifi_data[-1]['signalStrength'] = int(dbm)
                    
    except Exception as e:
        print(f"Error fetching WiFi data: {e}")
        
    return wifi_data

def get_precise_location(api_key):
    wifi_networks = get_wifi_networks()
    
    if not wifi_networks:
        print("No WiFi networks found. Falling back to IP geolocation.")
        return None
        
    print(f"Found {len(wifi_networks)} WiFi networks. Querying Google Geolocation API...")
    
    url = f"https://www.googleapis.com/geolocation/v1/geolocate?key={api_key}"
    data = {
        "considerIp": "true",
        "wifiAccessPoints": wifi_networks
    }
    
    try:
        response = requests.post(url, json=data)
        result = response.json()
        
        if 'location' in result:
            lat = result['location']['lat']
            lng = result['location']['lng']
            accuracy = result.get('accuracy', 'Unknown')
            print(f"Location found! Accuracy: {accuracy} meters")
            return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
        else:
            print(f"Google API Error: {result}")
            return None
    except Exception as e:
        print(f"Error making request to Google API: {e}")
        return None

if __name__ == "__main__":
    import yaml
    
    print("This script uses your device's WiFi hardware to pinpoint your exact location.")
    api_key = input("Please enter your Google Maps Geolocation API Key: ")
    
    if api_key:
        loc_url = get_precise_location(api_key)
        if loc_url:
            print(f"\nExact Location URL: {loc_url}")
    else:
        print("API key is required to test precise geolocation.")
