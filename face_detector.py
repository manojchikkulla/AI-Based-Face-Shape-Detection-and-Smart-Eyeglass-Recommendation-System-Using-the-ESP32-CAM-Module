        # ==========================================================
# File Name : face_detector.py
# Project   : AI-Based Face Shape Detection and
#             Smart Eyeglass Recommendation System
# ==========================================================

import cv2
import requests
import numpy as np

# ESP32-CAM Stream URL
from config0 import STREAM_URL
#STREAM_URL = "http://192.168.0.111:81/stream"

# Load OpenCV Haar Cascade Face Detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Connect to ESP32-CAM Stream
stream = requests.get(STREAM_URL, stream=True)

bytes_data = bytes()

while True:

    for chunk in stream.iter_content(chunk_size=1024):

        bytes_data += chunk

        a = bytes_data.find(b'\xff\xd8')
        b = bytes_data.find(b'\xff\xd9')

        if a != -1 and b != -1:

            jpg = bytes_data[a:b+2]
            bytes_data = bytes_data[b+2:]

            frame = cv2.imdecode(
                np.frombuffer(jpg, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            if frame is None:
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(100, 100)
            )

            for (x, y, w, h) in faces:

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Face Detected",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            cv2.imshow("Face Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                stream.close()
                cv2.destroyAllWindows()
                exit()