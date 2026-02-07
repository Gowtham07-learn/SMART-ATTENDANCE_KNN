from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from collections import deque

# ================ SETUP ================
video = cv2.VideoCapture(0)

face_cascade = cv2.CascadeClassifier(
    'data/haarcascade_frontalface_default.xml'
)
eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_eye.xml'
)

# ================ LOAD DATA ================
with open('data/names.pkl','rb') as f:
    LABELS = pickle.load(f)

with open('data/faces_data.pkl','rb') as f:
    FACES = pickle.load(f)

min_len = min(len(FACES), len(LABELS))
FACES = FACES[:min_len]
LABELS = LABELS[:min_len]

# ================ TRAIN ================
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

THRESHOLD = 3500

# Prediction history
prediction_buffer = deque(maxlen=3)

# Eye movement tracking for liveness
prev_eye_centers = {}
EYE_MOVEMENT_THRESHOLD = 2  # very lenient - minimum pixels
liveness_counter = {}
LIVENESS_NEEDED = 2  # need 2 frames of eye movement for attendance

imBackground = cv2.imread('background.jpeg')

# ================ ATTENDANCE SETUP ================
if not os.path.exists('Attendance'):
    os.makedirs('Attendance')

ts = time.time()
date = datetime.fromtimestamp(ts).strftime('%d-%m-%Y')

attendance_file = f'Attendance/Attendance_{date}.csv'
COL_NAMES = ['NAME', 'TIME']

# Load existing attendance
attendance_today = set()
if os.path.isfile(attendance_file):
    with open(attendance_file, 'r') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if row and row[0] != 'NAME':
                attendance_today.add(row[0])
else:
    with open(attendance_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(COL_NAMES)

unknown_cooldown = {}

# ================ MAIN LOOP ================
while True:
    ret, frame = video.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face_gray = gray[y:y+h, x:x+w]
        face_id = f"{x}_{y}"

        # -------- EYE DETECTION & MOVEMENT --------
        eyes = eye_cascade.detectMultiScale(face_gray, 1.1, 3)
        
        if len(eyes) >= 1:
            # Calculate current eye centers
            current_eye_centers = []
            for (ex, ey, ew, eh) in eyes:
                eye_center = (ex + ew // 2, ey + eh // 2)
                current_eye_centers.append(eye_center)
            
            # Check eye movement
            eye_movement_detected = False
            if face_id in prev_eye_centers and len(current_eye_centers) == len(prev_eye_centers[face_id]):
                total_movement = 0
                for curr, prev in zip(current_eye_centers, prev_eye_centers[face_id]):
                    movement = np.sqrt((curr[0] - prev[0])**2 + (curr[1] - prev[1])**2)
                    total_movement += movement
                avg_movement = total_movement / len(current_eye_centers)
                
                if avg_movement > EYE_MOVEMENT_THRESHOLD:
                    eye_movement_detected = True
            
            prev_eye_centers[face_id] = current_eye_centers
            
            # -------- FACE RECOGNITION --------
            resized = cv2.resize(face_gray, (50, 50)).flatten().reshape(1, -1)
            distances, _ = knn.kneighbors(resized)
            distance = distances[0][0]

            # Determine known or unknown
            if distance > THRESHOLD:
                name = 'Unknown'
            else:
                name = knn.predict(resized)[0]
            
            # Add to buffer for stability
            prediction_buffer.append(name)
            
            # -------- DISPLAY IF STABLE --------
            if prediction_buffer.count(name) >= 2:  # Just need 2 matches
                
                # Update liveness counter
                if name != 'Unknown':
                    if name not in liveness_counter:
                        liveness_counter[name] = 0
                    if eye_movement_detected:
                        liveness_counter[name] += 1
                    else:
                        liveness_counter[name] = max(0, liveness_counter[name] - 1)
                
                # DISPLAY (name only, no status)
                if name == 'Unknown':
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.rectangle(frame, (x, y-35), (x+w, y), (0, 0, 255), -1)
                    cv2.putText(frame, 'Unknown', (x+5, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                    
                    # Log unknown
                    current_time = time.time()
                    if face_id not in unknown_cooldown or current_time - unknown_cooldown[face_id] > 3:
                        unknown_cooldown[face_id] = current_time
                        log_time = datetime.fromtimestamp(current_time).strftime('%H:%M:%S')
                        print(f'[!] Unknown person detected at {log_time}')
                else:
                    # Known person - GREEN box, just show name
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.rectangle(frame, (x, y-35), (x+w, y), (0, 255, 0), -1)
                    cv2.putText(frame, name, (x+5, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
                    
                    # Mark attendance ONLY if liveness confirmed
                    if liveness_counter.get(name, 0) >= LIVENESS_NEEDED and name not in attendance_today:
                        attendance_today.add(name)
                        current_time = datetime.fromtimestamp(time.time()).strftime('%H:%M:%S')
                        with open(attendance_file, 'a', newline='') as csvfile:
                            writer = csv.writer(csvfile)
                            writer.writerow([name, current_time])
                        print(f'[+] Attendance marked for {name} at {current_time}')

    # Display on background
    if imBackground is not None:
        img = imBackground.copy()
        x_start = 180
        y_start = 80
        rect_width = 330
        rect_height = 580
        
        resized_frame = cv2.resize(frame, (rect_width, rect_height))
        bg_height, bg_width = img.shape[:2]
        
        x_end = min(x_start + rect_width, bg_width)
        y_end = min(y_start + rect_height, bg_height)
        
        actual_width = x_end - x_start
        actual_height = y_end - y_start
        frame_to_place = resized_frame[:actual_height, :actual_width]
        img[y_start:y_end, x_start:x_end] = frame_to_place
        
        cv2.imshow('Frame', img)
    else:
        cv2.imshow('Frame', frame)
    
    if cv2.waitKey(1) == ord('q'):
        break

video.release()
cv2.destroyAllWindows() 