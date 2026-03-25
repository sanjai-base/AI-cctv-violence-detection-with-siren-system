import os
import pygame
from twilio.rest import Client
import time
import geocoder

class AlertManager:
    def __init__(self, config, logger):
        self.config = config['alerts']
        self.logger = logger
        self.last_alert_time = 0
        self.cooldown = config['risk_assessment'].get('cooldown_seconds', 15)

        self.siren_enabled = self.config['siren']['enabled']
        if self.siren_enabled:
            audio_file = self.config['siren']['audio_file']
            if os.path.exists(audio_file):
                try:
                    pygame.mixer.init()
                    pygame.mixer.music.load(audio_file)
                    self.logger.info(f"Siren audio loaded from {audio_file}")
                except Exception as e:
                    self.logger.error(f"Failed to load pygame mixer for siren: {e}")
                    self.siren_enabled = False
            else:
                self.logger.warning(f"Siren audio file not found at {audio_file}. Siren disabled.")
                self.siren_enabled = False

        self.sms_enabled = self.config['sms']['enabled']
        if self.sms_enabled:
            if self.config['sms']['twilio_account_sid'] == "YOUR_TWILIO_SID":
                self.logger.warning("Twilio credentials not set. SMS alerts disabled.")
                self.sms_enabled = False
            else:
                try:
                    self.twilio_client = Client(
                        self.config['sms']['twilio_account_sid'],
                        self.config['sms']['twilio_auth_token']
                    )
                    self.from_num = self.config['sms']['twilio_phone_number']
                    self.to_nums = self.config['sms'].get('destination_phone_numbers', [])
                    if isinstance(self.to_nums, str):
                        self.to_nums = [self.to_nums]
                    self.logger.info(f"Twilio client initialized. Destinations: {self.to_nums}")
                except Exception as e:
                    self.logger.error(f"Failed to initialize Twilio: {e}")
                    self.sms_enabled = False

        self.location_config = self.config.get('location', {})
        self.location_enabled = self.location_config.get('enabled', False)
        self.current_location_url = "Location Unavailable"
        
        if self.location_enabled:
            method = self.location_config.get('method', 'ip')
            if method == 'static':
                self.logger.info("Using static fallback location...")
                lat = self.location_config.get('static_lat', '0.0')
                lng = self.location_config.get('static_lng', '0.0')
                self.current_location_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
                self.logger.info(f"SOS Location established: {self.current_location_url}")
            else:
                self.logger.info("Fetching IP-based global location for SOS tags...")
                try:
                    import requests
                    response = requests.get('https://ipinfo.io/json', timeout=5)
                    data = response.json()
                    loc = data.get('loc')
                    if loc:
                        lat, lng = loc.split(',')
                        self.current_location_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
                        self.logger.info(f"SOS Location established: {self.current_location_url}")
                except Exception as e:
                    self.logger.warning(f"Failed to fetch IP SOS location: {e}")


    def trigger_alert(self, risk_score, message="High-risk violent activity detected!"):
        current_time = time.time()
        
        if current_time - self.last_alert_time < self.cooldown:
            return False
            
        self.last_alert_time = current_time
        
        if self.siren_enabled:
            try:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play()
                    self.logger.info("Playing siren audio!")
            except Exception as e:
                self.logger.error(f"Error playing siren: {e}")

        if self.sms_enabled:
            try:
                full_message = f"SOS SECURITY ALERT: {message}\nRisk Score: {risk_score:.2f}"
                if self.location_enabled:
                    full_message += f"\nLocation: {self.current_location_url}"
                    
                for to_num in self.to_nums:
                    try:
                        msg = self.twilio_client.messages.create(
                            body=full_message,
                            from_=self.from_num,
                            to=to_num
                        )
                        self.logger.info(f"SMS alert dispatched to {to_num} via Twilio. SID: {msg.sid}")
                    except Exception as loop_e:
                        self.logger.error(f"Error sending SMS to {to_num}: {loop_e}")
            except Exception as e:
                self.logger.error(f"Error sending SMS: {e}")
                
        return True
