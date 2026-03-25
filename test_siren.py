import pygame
import time
import os

def test_siren():
    audio_file = os.path.join('assets', 'siren.mp3')
    print(f"Testing siren {audio_file}...")
    
    if os.path.exists(audio_file):
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(audio_file)
            print("Playing siren for 10 seconds...")
            pygame.mixer.music.play()
            time.sleep(16)
            pygame.mixer.music.stop()
            print("Test successful. Siren finished.")
        except Exception as e:
            print(f"Failed to play siren: {e}")
    else:
        print(f"Warning: {audio_file} does not exist.")

if __name__ == "__main__":
    test_siren()
