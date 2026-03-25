# AI CCTV Violence Detection System with SOS Alert

This project is a real-time CCTV surveillance system that uses a combination of YOLO (for tracking people) and a custom-trained CNN-LSTM neural network (for analyzing sequences of frames to detect violent behavior). 

When a fight or suspicious behavior is detected, the system will:
1. Trigger a loud 10-second European Police siren to deter attackers.
2. Send an automated SOS SMS via Twilio to predefined emergency contacts.
3. Include a precise Google Maps location link in the SMS.

## How to Run the Project for Presentations

To run this project from a fresh terminal, follow these steps exactly:

### 1. Open the Terminal
Open VS Code, ensure you are in the project folder, and open a new terminal.

### 2. Activate the Virtual Environment
You must activate the Python virtual environment to load all dependencies (PyTorch, OpenCV, Twilio, Pygame).
Run this command:
```powershell
.\venv\Scripts\activate
```
*(You should see `(venv)` appear at the start of your terminal prompt).*

### 3. Run the Main Surveillance Script
Start the live inference system. This will turn on your webcam, load the trained CNN-LSTM model on your GPU, and begin monitoring for violence.
```powershell
python main.py
```

### 4. Stop the System
To safely shut down the system during a demo, click on the live video window and press the **`q`** key on your keyboard.

## Configuration Details
If you need to tweak the system before a presentation, open `configs/config.yaml`:
- **`risk_assessment.alert_threshold`**: Adjust this if the SOS is triggering too easily (increase to `0.95`) or not easily enough (decrease to `0.80`).
- **`alerts.location.static_lat` / `static_lng`**: Change these coordinates to the exact GPS pin of your demonstration location so the SOS SMS sends the correct Google Maps link.
- **`alerts.sms.destination_phone_numbers`**: Add or remove phone numbers that should receive the emergency text.

## Model Training
If you ever need to re-train the model from scratch on new video data, run:
```powershell
python src/train.py
```
This is configured to automatically use your GPU (`cuda`) for heavily accelerated training times.
