# ==========================================================
# File Name : recommendation.py
# Project   : AI-Based Face Shape Detection and
#             Smart Eyeglass Recommendation System
# ==========================================================

import cv2
import requests
import numpy as np
import time
import math
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ==========================================================
# ESP32-CAM STREAM URL
# ==========================================================
from config0 import STREAM_URL
#STREAM_URL = "http://192.168.0.111:81/stream"


# ==========================================================
# MEDIAPIPE MODEL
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
# DISTANCE FUNCTION
# ==========================================================

def distance(point1, point2):

    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )


# ==========================================================
# FACE SHAPE CLASSIFICATION
# ==========================================================

def classify_face_shape(landmarks):

    # Important facial landmarks

    forehead_left = landmarks[127]
    forehead_right = landmarks[356]

    cheek_left = landmarks[234]
    cheek_right = landmarks[454]

    jaw_left = landmarks[172]
    jaw_right = landmarks[397]

    forehead_top = landmarks[10]
    chin = landmarks[152]


    # Calculate measurements

    forehead_width = distance(
        forehead_left,
        forehead_right
    )

    cheek_width = distance(
        cheek_left,
        cheek_right
    )

    jaw_width = distance(
        jaw_left,
        jaw_right
    )

    face_height = distance(
        forehead_top,
        chin
    )


    # Calculate ratios

    width_height_ratio = cheek_width / face_height

    forehead_ratio = forehead_width / cheek_width

    jaw_ratio = jaw_width / cheek_width


    # ======================================================
    # FACE SHAPE CLASSIFICATION
    # ======================================================

    if width_height_ratio < 0.67:

        shape = "Oblong"

    elif width_height_ratio >= 0.67 and width_height_ratio > 0.78:

        if abs(forehead_ratio - jaw_ratio) < 0.18:

            shape = "Round"

        else:

            shape = "Oval"

    elif forehead_ratio > 0.78 and jaw_ratio < 0.72:

        shape = "Heart"

    elif (
        cheek_width > forehead_width * 1.10
        and cheek_width > jaw_width * 1.10
    ):

        shape = "Diamond"

    elif (
        abs(forehead_ratio - jaw_ratio) < 0.12
        and width_height_ratio >= 0.72
        and width_height_ratio <= 0.82
    ):

        shape = "Square"

    else:

        shape = "Oval"


    return shape


# ==========================================================
# EYEGLASS RECOMMENDATION
# ==========================================================

def recommend_glasses(face_shape):

    recommendations = {

        "Oval":
            "Rectangle / Square Frames",

        "Round":
            "Rectangle / Wayfarer Frames",

        "Square":
            "Round / Oval Frames",

        "Heart":
            "Round / Cat-Eye Frames",

        "Diamond":
            "Oval / Rimless Frames",

        "Oblong":
            "Oversized / Wayfarer Frames"

    }

    return recommendations.get(
        face_shape,
        "Choose a comfortable frame"
    )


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
# READ VIDEO STREAM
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
        # DECODE IMAGE
        # ==================================================

        frame = cv2.imdecode(
            np.frombuffer(jpg, dtype=np.uint8),
            cv2.IMREAD_COLOR
        )

        if frame is None:
            continue


        # ==================================================
        # CONVERT BGR → RGB
        # ==================================================

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )


        # ==================================================
        # CREATE MEDIAPIPE IMAGE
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
        # DETECT FACE LANDMARKS
        # ==================================================

        result = landmarker.detect_for_video(
            mp_image,
            timestamp_ms
        )


        # ==================================================
        # FACE DETECTED
        # ==================================================

        if result.face_landmarks:

            landmarks = result.face_landmarks[0]


            # ------------------------------------------------
            # DETECT FACE SHAPE
            # ------------------------------------------------

            face_shape = classify_face_shape(
                landmarks
            )


            # ------------------------------------------------
            # GET GLASSES RECOMMENDATION
            # ------------------------------------------------

            glasses = recommend_glasses(
                face_shape
            )


            # ------------------------------------------------
            # DISPLAY FACE SHAPE
            # ------------------------------------------------

            cv2.putText(
                frame,
                "Face Shape: " + face_shape,
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2
            )


            # ------------------------------------------------
            # DISPLAY RECOMMENDATION
            # ------------------------------------------------

            cv2.putText(
                frame,
                "Recommended:",
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2
            )


            cv2.putText(
                frame,
                glasses,
                (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.60,
                (255, 255, 0),
                2
            )


            # ------------------------------------------------
            # DRAW FACE LANDMARKS
            # ------------------------------------------------

            height, width, _ = frame.shape

            for landmark in landmarks:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    1,
                    (0, 255, 0),
                    -1
                )


        # ==================================================
        # NO FACE DETECTED
        # ==================================================

        else:

            cv2.putText(
                frame,
                "No Face Detected",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 0, 255),
                2
            )


        # ==================================================
        # DISPLAY
        # ==================================================

        cv2.imshow(
            "ESP32-CAM - Smart Eyeglass Recommendation",
            frame
        )


        # ==================================================
        # PRESS Q TO EXIT
        # ==================================================

        if cv2.waitKey(1) & 0xFF == ord('q'):

            break


# ==========================================================
# CLOSE
# ==========================================================

stream.close()

landmarker.close()

cv2.destroyAllWindows()