# ==========================================================
# File Name : landmark_detector.py
# Project   : AI-Based Face Shape Detection and
#             Smart Eyeglass Recommendation System
# ==========================================================

import cv2
import requests
import numpy as np
import time
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ==========================================================
# ESP32-CAM STREAM URL
# ==========================================================
from config0 import STREAM_URL
#STREAM_URL = "http://192.168.0.111:81/stream"


# ==========================================================
# FACE LANDMARKER MODEL
# ==========================================================

MODEL_PATH = "models/face_landmarker.task"


# ==========================================================
# CREATE FACE LANDMARKER
# ==========================================================

base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)

options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1,
    min_face_detection_confidence=0.5,
    min_face_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

landmarker = vision.FaceLandmarker.create_from_options(options)


# ==========================================================
# CONNECT TO ESP32-CAM
# ==========================================================

print("Connecting to ESP32-CAM...")

stream = requests.get(
    STREAM_URL,
    stream=True,
    timeout=10
)

print("ESP32-CAM stream connected!")


# ==========================================================
# READ IMAGE STREAM
# ==========================================================

bytes_data = bytes()

start_time = time.time()


for chunk in stream.iter_content(chunk_size=1024):

    bytes_data += chunk

    a = bytes_data.find(b'\xff\xd8')
    b = bytes_data.find(b'\xff\xd9')

    if a != -1 and b != -1:

        jpg = bytes_data[a:b + 2]

        bytes_data = bytes_data[b + 2:]


        # ==================================================
        # CONVERT JPEG TO IMAGE
        # ==================================================

        frame = cv2.imdecode(
            np.frombuffer(jpg, dtype=np.uint8),
            cv2.IMREAD_COLOR
        )

        if frame is None:
            continue


        # ==================================================
        # CONVERT BGR TO RGB
        # ==================================================

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )


        # ==================================================
        # CONVERT TO MEDIAPIPE IMAGE
        # ==================================================

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )


        # ==================================================
        # TIMESTAMP
        # ==================================================

        timestamp_ms = int(
            (time.time() - start_time) * 1000
        )


        # ==================================================
        # DETECT FACIAL LANDMARKS
        # ==================================================

        result = landmarker.detect_for_video(
            mp_image,
            timestamp_ms
        )


        # ==================================================
        # DRAW LANDMARKS
        # ==================================================

        if result.face_landmarks:

            cv2.putText(
                frame,
                "Facial Landmarks Detected",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            for face_landmarks in result.face_landmarks:

                height, width, _ = frame.shape

                for landmark in face_landmarks:

                    x = int(landmark.x * width)
                    y = int(landmark.y * height)

                    # Draw landmark point
                    cv2.circle(
                        frame,
                        (x, y),
                        1,
                        (0, 255, 0),
                        -1
                    )


        else:

            cv2.putText(
                frame,
                "No Face Detected",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )


        # ==================================================
        # DISPLAY
        # ==================================================

        cv2.imshow(
            "ESP32-CAM - Facial Landmark Detection",
            frame
        )


        # ==================================================
        # PRESS Q TO EXIT
        # ==================================================

        if cv2.waitKey(1) & 0xFF == ord('q'):

            break


# ==========================================================
# CLOSE EVERYTHING
# ==========================================================

stream.close()
landmarker.close()
cv2.destroyAllWindows()