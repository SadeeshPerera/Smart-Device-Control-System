# Smart Device Control System

An IoT-based lecture hall appliance automation and remote control system built to reduce electricity waste when rooms are left unoccupied. The system combines an ESP32 relay controller, an ESP32-CAM module, Python OpenCV SSD MobileNet v3 person detection, and Firebase Realtime Database to control air conditioners, fans, and lights automatically or remotely. This project was co-presented as a research poster at the Faculty of Computing and Technology Students Research Symposium (FCTSRS 2025) on 10th October 2025 at the University of Kelaniya.

## My Role

**Sadeesh Perera (K.S.K.Y. Perera) – Database Developer (Firebase)**

- Designed the Firebase Realtime Database (NoSQL) schema to sync live appliance states (`AC`, `FAN`, `LIGHT`), `ManualMode` toggles, and notification history with low latency.
- Connected real-time state updates between the centralized Python control script and the mobile control interface.
- Integrated Firebase Cloud Messaging (FCM v1) push notifications to alert administrators when lecture hall devices change state.
- Co-presented the hardware prototype and research poster at FCTSRS 2025.

## How It Works

The system supports two operating modes controlled through Firebase Realtime Database:

- **Auto Mode:** The ESP32-CAM serves JPEG frames over HTTP at `/cam-hi.jpg` (800x600). The centralized Python script fetches frames and runs OpenCV's SSD MobileNet v3 model (trained on COCO) to detect people. When a person is detected, the script sends HTTP requests to the ESP32 controller (`/relay_on` and `/relay_off`) to switch active-LOW relays on GPIO pins 2, 4, and 5, updates the `AC`, `FAN`, and `LIGHT` states in Firebase, and sends an FCM push notification. If no person is detected for 15 seconds, the relays are turned OFF automatically and the updated states are pushed to Firebase.
- **Manual Mode:** Setting `ManualMode` to `true` in Firebase pauses camera-based detection in the main Python loop. The script instead polls the `AC`, `FAN`, and `LIGHT` boolean flags from Firebase and mirrors manual toggles from the mobile interface directly to the ESP32 relays.

## Firebase Realtime Database Structure

```json
{
  "Lec_hall": {
    "LCH 9": {
      "AC": false,
      "FAN": false,
      "LIGHT": false,
      "ManualMode": false
    },
    "Notification": {
      "1760070000": "LCH 9 AC turned ON - AC relay was activated",
      "1760070900": "LCH 9 AC turned OFF - AC relay was deactivated"
    }
  }
}
```

## Tech Stack

- **Database & Messaging:** Firebase Realtime Database, Firebase Admin SDK (OAuth2 service account), Firebase Cloud Messaging (FCM v1)
- **Centralized Processing:** Python, OpenCV (`cv2.dnn`), SSD MobileNet v3 (COCO), NumPy, Requests
- **Hardware & Firmware:** ESP32, ESP32-CAM (`esp32cam`), Arduino C/C++, 4-Channel Relay Module

## Repository Structure

- `centralized-system/` — Main Python control script (`Person_detection_Pin_output_copy.py`) and SSD MobileNet v3 COCO model files (`coco.names`, `frozen_inference_graph.pb`, `ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt`).
- `firmware/` — Arduino sketches for the ESP32 relay controller (`FINAL_ESP32_MICRO.ino`) and ESP32-CAM HTTP image server (`Object_detection_with_esp32cam.ino`).
- `docs/` — Project proposal (`Project_Proposal.pdf`), FCTSRS 2025 one-page abstract (`FCTSRS_2025_Abstract.pdf`), and research poster (`FCTSRS_2025_Poster.png`).
- `media/` — System architecture diagram, hardware prototype photo, demo video, symposium certificate, and team photo.

## Configuration & Security Note

All sensitive configuration values—including Wi-Fi credentials (`YOUR_WIFI_SSID`, `YOUR_WIFI_PASSWORD`), local ESP32 IP addresses (`YOUR_ESP32_CAM_IP`, `YOUR_ESP32_CONTROLLER_IP`), Firebase Database URLs, Project ID (`YOUR_FIREBASE_PROJECT_ID`), and FCM device tokens (`YOUR_FCM_DEVICE_TOKEN`)—have been replaced with placeholders. Firebase service account JSON files (`serviceAccountKey.json`, `*-firebase-adminsdk-*.json`) are excluded via `.gitignore`. Before running locally, fill in your own network and Firebase details in the firmware sketches and Python script, and place your Firebase service account key as `serviceAccountKey.json` inside `centralized-system/`.

## Demo & Documentation

- [System Demo Video (MP4)](media/system-demo.mp4)
- [FCTSRS 2025 One-Page Abstract (PDF)](docs/FCTSRS_2025_Abstract.pdf)
- [Project Proposal (PDF)](docs/Project_Proposal.pdf)
- [Research Poster (PNG)](docs/FCTSRS_2025_Poster.png)

## Visuals

### System Architecture

![System Architecture](media/system-architecture.png)

### Hardware Prototype

![Hardware Prototype](media/hardware.jpg)

### Research Poster (FCTSRS 2025)

![Research Poster (FCTSRS 2025)](docs/FCTSRS_2025_Poster.png)

### Certificate of Presentation

![Certificate of Presentation](media/FCTSRS_2025_Certificate.jpeg)

### Project Team at FCTSRS 2025

![Project Team at FCTSRS 2025](media/team-symposium-photo.jpg)

## Team

Group 15 — Faculty of Computing and Technology, University of Kelaniya:

- **Sadeesh Perera (K.S.K.Y. Perera)** – Database Developer (Firebase Realtime Database)
- W.A.K.H. Wijesingha
- T.I. Athapaththu
- M.H.V. Randima
- T.M.B.M. Thennakoon

**Supervisor:** Dr. Chanaka Udayanga
