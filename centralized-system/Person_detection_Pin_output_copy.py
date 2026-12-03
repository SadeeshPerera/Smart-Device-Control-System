import cv2
import urllib.request
import urllib.error
import numpy as np
import time
import requests  # Needed for Firebase
import json
import google.auth
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from datetime import datetime, timedelta



# ESP32 Camera and Relay Controller IP
camera_url = 'http://YOUR_ESP32_CAM_IP/cam-hi.jpg'
esp32_ip = 'http://YOUR_ESP32_CONTROLLER_IP'

# Firebase Realtime Database settings
FIREBASE_URL = 'https://YOUR_PROJECT_ID-default-rtdb.asia-southeast1.firebasedatabase.app/Lec_hall/LCH 9'
relay_labels = ['AC', 'FAN', 'LIGHT']

# Firebase update function
def update_firebase_relay_state(relay_name, state):
    try:
        url = f"{FIREBASE_URL}/{relay_name}.json"
        response = requests.put(url, json=state)
        if response.status_code == 200:
            print(f"Firebase updated: {relay_name} = {state}")
        else:
            print(f"Firebase update failed: {response.status_code}", response.text)
    except Exception as e:
        print(f"Error updating Firebase: {e}")

# OpenCV window and model setup
cv2.namedWindow('SYPIT CAM #001', cv2.WINDOW_AUTOSIZE)

with open('coco.names', 'rt') as f:
    classNames = f.read().rstrip('\n').split('\n')

configPath = 'ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt'
weightsPath = 'frozen_inference_graph.pb'


net = cv2.dnn_DetectionModel(weightsPath, configPath)
net.setInputSize(320, 320)
net.setInputScale(1.0 / 127.5)
net.setInputMean((127.5, 127.5, 127.5))
net.setInputSwapRB(True)


relay_states = [False, False, False]
no_human_start_time = None
wait_time = 15  # Time to wait before turning off relays

def send_relay_command(relay_id, turn_on):
    try:
        url = f'{esp32_ip}/relay_on?id={relay_id}' if turn_on else f'{esp32_ip}/relay_off?id={relay_id}'
        urllib.request.urlopen(url)
        print(f"Relay {relay_id + 1} turned", "ON" if turn_on else "OFF")
    except urllib.error.URLError as e:
        print(f"Relay {relay_id + 1} control failed:", e)




# Application and DATABASE Configurations

SERVICE_ACCOUNT_FILE = 'serviceAccountKey.json'
PROJECT_ID = 'YOUR_FIREBASE_PROJECT_ID'
DEVICE_TOKEN = 'YOUR_FCM_DEVICE_TOKEN'
SCOPES = ['https://www.googleapis.com/auth/firebase.messaging']
DB_URL = 'https://YOUR_PROJECT_ID-default-rtdb.asia-southeast1.firebasedatabase.app'




def delete_old_notifications():
    try:
        cutoff_time = datetime.now() - timedelta(days=3)
        db_url = f"{DB_URL}/Lec_hall/LCH 9/Notification.json"
        response = requests.get(db_url)

        if response.status_code == 200 and response.json():
            data = response.json()
            for timestamp, message in data.items():
                try:
                    entry_time = datetime.strptime(timestamp, '%H:%M %d-%m-%Y')
                    if entry_time < cutoff_time:
                        del_url = f"{DB_URL}/Lec_hall/Notification/{timestamp}.json"
                        del_response = requests.delete(del_url)
                        if del_response.status_code == 200:
                            print(f"🗑️ Deleted old notification: {timestamp}")
                except ValueError:
                    print(f"❌ Skipping invalid timestamp format: {timestamp}")
        else:
            print("ℹ️ No notification data to clean.")
    except Exception as e:
        print("❌ Error deleting old notifications:", e)




def send_firebase_notification(title, body):
    try:
        # Authenticate with Firebase
        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES
        )
        credentials.refresh(Request())
        access_token = credentials.token

        # Send push notification
        fcm_url = f'https://fcm.googleapis.com/v1/projects/{PROJECT_ID}/messages:send'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json; UTF-8',
        }
        payload = {
            "message": {
                "token": DEVICE_TOKEN,
                "notification": {
                    "title": title,
                    "body": body
                }
            }
        }

        fcm_response = requests.post(fcm_url, headers=headers, json=payload)
        print("🔔 Notification sent:", title, "-", body)
        print("FCM status:", fcm_response.status_code)

        # Push message into Notification history
        notif_message = f"{title} - {body}"
        timestamp = str(int(time.time()))  # Use Unix timestamp as unique key
        db_path = f"{DB_URL}/Lec_hall/Notification/{timestamp}.json"
        db_response = requests.put(db_path, json=notif_message)

        if db_response.status_code == 200:
            print("📝 Notification history saved to database.")
        else:
            print("❌ Failed to save notification:", db_response.text)

    except Exception as e:
        print("❌ Error:", e)





# Manual mode

def get_manual_mode_state():
    try:
        url = f"{FIREBASE_URL}/ManualMode.json"
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()  # True or False
    except Exception as e:
        print("Error fetching manual mode state:", e)
    return False  # Default to auto mode if error


def get_manual_relay_states():
    try:
        states = []
        for label in relay_labels:
            url = f"{FIREBASE_URL}/{label}.json"
            response = requests.get(url)
            if response.status_code == 200:
                states.append(response.json())
            else:
                states.append(False)  # Default OFF if error
        return states
    except Exception as e:
        print("Error fetching manual relay states:", e)
        return [False, False, False]







# Main System Loop
while True:
    try:
        manual_mode = get_manual_mode_state()

        if manual_mode:
            # Manual Mode: Control relays from Firebase
            manual_states = get_manual_relay_states()
            for i in range(3):
                if manual_states[i] != relay_states[i]:
                    send_relay_command(i, manual_states[i])
                    relay_states[i] = manual_states[i]
                    print(f"Manual mode: Relay {relay_labels[i]} set to", manual_states[i])
            time.sleep(2)
            continue  # Skip rest of the loop

        # AUTO MODE (Human Detection Active)
        imgResp = urllib.request.urlopen(camera_url)
        imgNp = np.array(bytearray(imgResp.read()), dtype=np.uint8)
        img = cv2.imdecode(imgNp, -1)
        img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)

        # Detect people
        classIds, confs, bbox = net.detect(img, confThreshold=0.5)

        person_detected = False
        if len(classIds) != 0:
            for classId, confidence, box in zip(classIds.flatten(), confs.flatten(), bbox):
                className = classNames[classId - 1]
                if className.lower() == "person":
                    person_detected = True
                    cv2.rectangle(img, box, color=(0, 255, 0), thickness=3)
                    cv2.putText(img, className, (box[0]+10, box[1]+30),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)

        current_time = time.time()

        if person_detected:
            no_human_start_time = None
            for i in range(3):
                if not relay_states[i]:
                    send_relay_command(i, True)
                    relay_states[i] = True
                    update_firebase_relay_state(relay_labels[i], True)
                    send_firebase_notification(
                        f"LCH 9 {relay_labels[i]} turned ON",
                        f"{relay_labels[i]} relay was activated"
                    )
        else:
            if no_human_start_time is None:
                no_human_start_time = current_time
            elif current_time - no_human_start_time > wait_time:
                for i in range(3):
                    if relay_states[i]:
                        send_relay_command(i, False)
                        relay_states[i] = False
                        update_firebase_relay_state(relay_labels[i], False)
                        send_firebase_notification(
                            f"LCH 9 {relay_labels[i]} turned OFF",
                            f"{relay_labels[i]} relay was deactivated"
                        )

        cv2.imshow('SYPIT CAM #001', img)
        if cv2.waitKey(5) & 0xFF == 27:
            break

    except Exception as e:
        print("Error:", e)
        continue

cv2.destroyAllWindows()

