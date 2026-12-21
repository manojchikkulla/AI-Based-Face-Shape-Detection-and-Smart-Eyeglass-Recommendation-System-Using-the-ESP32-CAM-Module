# ==========================================================
# File Name : camera_stream.py
# Project   : AI-Based Face Shape Detection and
#             Smart Eyeglass Recommendation System
# ==========================================================

import cv2
import requests
import numpy as np

# Replace this if your ESP32 IP changes
from config0 import STREAM_URL
#STREAM_URL = "http://192.168.0.111:81/stream"

stream = requests.get(STREAM_URL, stream=True)

bytes_data = bytes()

for chunk in stream.iter_content(chunk_size=1024):

    bytes_data += chunk

    a = bytes_data.find(b'\xff\xd8')
    b = bytes_data.find(b'\xff\xd9')

    if a != -1 and b != -1:

        jpg = bytes_data[a:b+2]
        bytes_data = bytes_data[b+2:]

        frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)

        if frame is None:
            continue

        cv2.imshow("ESP32-CAM Live Stream", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cv2.destroyAllWindows()