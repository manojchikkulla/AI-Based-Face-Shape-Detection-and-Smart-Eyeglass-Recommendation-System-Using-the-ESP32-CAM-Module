# # ==========================================================
# # File Name : main.py
# # Project   : AI-Based Face Shape Detection and
# #             Smart Eyeglass Recommendation System
# # ==========================================================

# import cv2
# import requests
# import numpy as np
# import time
# import math
# import mediapipe as mp

# from mediapipe.tasks import python
# from mediapipe.tasks.python import vision


# # ==========================================================
# # ESP32-CAM STREAM URL
# # ==========================================================
# from config0 import STREAM_URL
# #STREAM_URL = "http://192.168.0.111:81/stream"


# # ==========================================================
# # MEDIAPIPE FACE LANDMARKER MODEL
# # ==========================================================

# MODEL_PATH = "models/face_landmarker.task"              


# # ==========================================================
# # CREATE MEDIAPIPE FACE LANDMARKER
# # ==========================================================

# base_options = python.BaseOptions(
#     model_asset_path=MODEL_PATH
# )

# options = vision.FaceLandmarkerOptions(
#     base_options=base_options,
#     running_mode=vision.RunningMode.VIDEO,
#     num_faces=1,
#     min_face_detection_confidence=0.5,
#     min_face_presence_confidence=0.5,
#     min_tracking_confidence=0.5
# )

# landmarker = vision.FaceLandmarker.create_from_options(
#     options
# )


# # ==========================================================
# # DISTANCE BETWEEN TWO LANDMARKS
# # ==========================================================

# def distance(point1, point2):

#     return math.sqrt(
#         (point1.x - point2.x) ** 2 +
#         (point1.y - point2.y) ** 2
#     )


# # ==========================================================
# # FACE SHAPE DETECTION
# # ==========================================================

# def classify_face_shape(landmarks):

#     # ------------------------------------------------------
#     # Facial landmark points
#     # ------------------------------------------------------

#     forehead_left = landmarks[127]
#     forehead_right = landmarks[356]

#     cheek_left = landmarks[234]
#     cheek_right = landmarks[454]

#     jaw_left = landmarks[172]
#     jaw_right = landmarks[397]

#     forehead_top = landmarks[10]
#     chin = landmarks[152]


#     # ------------------------------------------------------
#     # Calculate facial measurements
#     # ------------------------------------------------------

#     forehead_width = distance(
#         forehead_left,
#         forehead_right
#     )

#     cheek_width = distance(
#         cheek_left,
#         cheek_right
#     )

#     jaw_width = distance(
#         jaw_left,
#         jaw_right
#     )

#     face_height = distance(
#         forehead_top,
#         chin
#     )


#     # ------------------------------------------------------
#     # Calculate ratios
#     # ------------------------------------------------------

#     width_height_ratio = (
#         cheek_width / face_height
#     )

#     forehead_ratio = (
#         forehead_width / cheek_width
#     )

#     jaw_ratio = (
#         jaw_width / cheek_width
#     )


#     # ------------------------------------------------------
#     # Classify face
#     # ------------------------------------------------------

#     if width_height_ratio < 0.67:

#         shape = "Oblong"

#     elif width_height_ratio > 0.78:

#         if abs(forehead_ratio - jaw_ratio) < 0.18:

#             shape = "Round"

#         else:

#             shape = "Oval"

#     elif (
#         forehead_ratio > 0.78
#         and jaw_ratio < 0.72
#     ):

#         shape = "Heart"

#     elif (
#         cheek_width > forehead_width * 1.10
#         and cheek_width > jaw_width * 1.10
#     ):

#         shape = "Diamond"

#     elif (
#         abs(forehead_ratio - jaw_ratio) < 0.12
#         and 0.72 <= width_height_ratio <= 0.82
#     ):

#         shape = "Square"

#     else:

#         shape = "Oval"


#     return shape


# # ==========================================================
# # EYEGLASS RECOMMENDATION
# # ==========================================================

# def recommend_glasses(face_shape):

#     recommendations = {

#         "Oval":
#             "Rectangle / Square",

#         "Round":
#             "Rectangle / Wayfarer",

#         "Square":
#             "Round / Oval",

#         "Heart":
#             "Round / Cat-Eye",

#         "Diamond":
#             "Oval / Rimless",

#         "Oblong":
#             "Oversized / Wayfarer"
#     }

#     return recommendations.get(
#         face_shape,
#         "Comfortable Frame"
#     )


# # ==========================================================
# # CONNECT TO ESP32-CAM
# # ==========================================================

# print("------------------------------------------")
# print(" AI FACE SHAPE & EYEGLASS RECOMMENDATION")
# print("------------------------------------------")

# print("Connecting to ESP32-CAM...")

# try:

#     stream = requests.get(
#         STREAM_URL,
#         stream=True,
#         timeout=10
#     )

#     stream.raise_for_status()

#     print("ESP32-CAM stream connected!")

# except requests.RequestException as error:

#     print("Unable to connect to ESP32-CAM.")
#     print("Check the ESP32 IP address and Wi-Fi.")
#     print("Error:", error)

#     landmarker.close()

#     exit()


# # ==========================================================
# # VIDEO STREAM PROCESSING
# # ==========================================================

# bytes_data = bytes()

# start_time = time.time()


# for chunk in stream.iter_content(
#     chunk_size=1024
# ):

#     bytes_data += chunk


#     # ------------------------------------------------------
#     # Find JPEG start and end
#     # ------------------------------------------------------

#     a = bytes_data.find(b'\xff\xd8')

#     b = bytes_data.find(b'\xff\xd9')


#     if a == -1 or b == -1:

#         continue


#     jpg = bytes_data[a:b + 2]

#     bytes_data = bytes_data[b + 2:]


#     # ------------------------------------------------------
#     # Decode JPEG
#     # ------------------------------------------------------

#     frame = cv2.imdecode(
#         np.frombuffer(
#             jpg,
#             dtype=np.uint8
#         ),
#         cv2.IMREAD_COLOR
#     )


#     if frame is None:

#         continue


#     # ------------------------------------------------------
#     # Convert BGR → RGB
#     # ------------------------------------------------------

#     rgb_frame = cv2.cvtColor(
#         frame,
#         cv2.COLOR_BGR2RGB
#     )


#     # ------------------------------------------------------
#     # Create MediaPipe image
#     # ------------------------------------------------------

#     mp_image = mp.Image(
#         image_format=mp.ImageFormat.SRGB,
#         data=rgb_frame
#     )


#     # ------------------------------------------------------
#     # Timestamp
#     # ------------------------------------------------------

#     timestamp_ms = int(
#         (time.time() - start_time) * 1000
#     )


#     # ------------------------------------------------------
#     # Detect facial landmarks
#     # ------------------------------------------------------

#     result = landmarker.detect_for_video(
#         mp_image,
#         timestamp_ms
#     )


#     # ======================================================
#     # FACE DETECTED
#     # ======================================================

#     if result.face_landmarks:

#         landmarks = result.face_landmarks[0]


#         # --------------------------------------------------
#         # Determine face shape
#         # --------------------------------------------------

#         face_shape = classify_face_shape(
#             landmarks
#         )


#         # --------------------------------------------------
#         # Recommend glasses
#         # --------------------------------------------------

#         glasses = recommend_glasses(
#             face_shape
#         )


#         # --------------------------------------------------
#         # Display face shape
#         # --------------------------------------------------

#         cv2.putText(
#             frame,
#             "Face Shape: " + face_shape,
#             (10, 35),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.75,
#             (0, 255, 0),
#             2
#         )


#         # --------------------------------------------------
#         # Display recommendation
#         # --------------------------------------------------

#         cv2.putText(
#             frame,
#             "Recommended Frames:",
#             (10, 70),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.60,
#             (255, 255, 0),
#             2
#         )


#         cv2.putText(
#             frame,
#             glasses,
#             (10, 100),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.65,
#             (255, 255, 0),
#             2
#         )


#         # --------------------------------------------------
#         # Draw facial landmarks
#         # --------------------------------------------------

#         height, width, _ = frame.shape


#         for landmark in landmarks:

#             x = int(
#                 landmark.x * width
#             )

#             y = int(
#                 landmark.y * height
#             )


#             # Only draw landmarks inside frame

#             if (
#                 0 <= x < width
#                 and 0 <= y < height
#             ):

#                 cv2.circle(
#                     frame,
#                     (x, y),
#                     1,
#                     (0, 255, 0),
#                     -1
#                 )


#     # ======================================================
#     # NO FACE DETECTED
#     # ======================================================

#     else:

#         cv2.putText(
#             frame,
#             "No Face Detected",
#             (10, 35),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.75,
#             (0, 0, 255),
#             2
#         )


#     # ======================================================
#     # DISPLAY FINAL RESULT
#     # ======================================================

#     cv2.imshow(
#         "AI Face Shape & Eyeglass Recommendation",
#         frame
#     )


#     # ------------------------------------------------------
#     # Press Q to quit
#     # ------------------------------------------------------

#     if cv2.waitKey(1) & 0xFF == ord('q'):

#         break


# # ==========================================================
# # CLEANUP
# # ==========================================================

# stream.close()

# landmarker.close()

# cv2.destroyAllWindows()

# print("Program stopped.")


# ==========================================================
# File Name : main.py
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

from config0 import STREAM_URL


# ==========================================================
# MEDIAPIPE FACE LANDMARKER MODEL
# ==========================================================

MODEL_PATH = "models/face_landmarker.task"


# ==========================================================
# CREATE MEDIAPIPE FACE LANDMARKER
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

landmarker = vision.FaceLandmarker.create_from_options(
    options
)


# ==========================================================
# DISTANCE BETWEEN TWO LANDMARKS
# ==========================================================

def distance(point1, point2):

    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )


# ==========================================================
# FACE SHAPE DETECTION
# ==========================================================

def classify_face_shape(landmarks):

    # ------------------------------------------------------
    # Facial landmark points
    # ------------------------------------------------------

    forehead_left = landmarks[127]
    forehead_right = landmarks[356]

    cheek_left = landmarks[234]
    cheek_right = landmarks[454]

    jaw_left = landmarks[172]
    jaw_right = landmarks[397]

    forehead_top = landmarks[10]
    chin = landmarks[152]


    # ------------------------------------------------------
    # Calculate facial measurements
    # ------------------------------------------------------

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


    # ------------------------------------------------------
    # Avoid division by zero
    # ------------------------------------------------------

    if (
        face_height == 0
        or cheek_width == 0
    ):

        return "Oval"


    # ------------------------------------------------------
    # Calculate ratios
    # ------------------------------------------------------

    width_height_ratio = (
        cheek_width / face_height
    )

    forehead_ratio = (
        forehead_width / cheek_width
    )

    jaw_ratio = (
        jaw_width / cheek_width
    )


    # ------------------------------------------------------
    # Classify face
    # ------------------------------------------------------

    if width_height_ratio < 0.67:

        shape = "Oblong"

    elif width_height_ratio > 0.78:

        if abs(
            forehead_ratio - jaw_ratio
        ) < 0.18:

            shape = "Round"

        else:

            shape = "Oval"

    elif (
        forehead_ratio > 0.78
        and jaw_ratio < 0.72
    ):

        shape = "Heart"

    elif (
        cheek_width > forehead_width * 1.10
        and cheek_width > jaw_width * 1.10
    ):

        shape = "Diamond"

    elif (
        abs(
            forehead_ratio - jaw_ratio
        ) < 0.12
        and 0.72 <= width_height_ratio <= 0.82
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
            "Rectangle / Square",

        "Round":
            "Rectangle / Wayfarer",

        "Square":
            "Round / Oval",

        "Heart":
            "Round / Cat-Eye",

        "Diamond":
            "Oval / Rimless",

        "Oblong":
            "Oversized / Wayfarer"
    }

    return recommendations.get(
        face_shape,
        "Comfortable Frame"
    )


# ==========================================================
# PROGRAM START
# ==========================================================

print()
print("------------------------------------------")
print(" AI FACE SHAPE & EYEGLASS RECOMMENDATION")
print("------------------------------------------")
print()

print("ESP32-CAM STREAM:")
print(STREAM_URL)
print()

print("Connecting to ESP32-CAM...")


# ==========================================================
# CONNECT TO ESP32-CAM
# ==========================================================

try:

    stream = requests.get(
        STREAM_URL,
        stream=True,
        timeout=10
    )

    stream.raise_for_status()

    print("ESP32-CAM stream connected!")
    print()


except requests.RequestException as error:

    print()
    print("ERROR: Unable to connect to ESP32-CAM.")
    print("Check:")
    print("1. ESP32-CAM is powered ON")
    print("2. ESP32-CAM and laptop are on same Wi-Fi")
    print("3. STREAM_URL in config0.py is correct")
    print()
    print("Error:")
    print(error)

    landmarker.close()

    exit()


# ==========================================================
# VIDEO STREAM PROCESSING
# ==========================================================

bytes_data = b""

start_time = time.time()

frame_count = 0


try:

    for chunk in stream.iter_content(
        chunk_size=1024
    ):

        # --------------------------------------------------
        # Ignore empty chunks
        # --------------------------------------------------

        if not chunk:

            continue


        # --------------------------------------------------
        # Add incoming data
        # --------------------------------------------------

        bytes_data += chunk


        # --------------------------------------------------
        # Find JPEG START marker
        # FF D8
        # --------------------------------------------------

        a = bytes_data.find(
            b'\xff\xd8'
        )


        # --------------------------------------------------
        # JPEG START not found
        # --------------------------------------------------

        if a == -1:

            # Keep the last byte because it may be
            # the first byte of the next marker.

            bytes_data = bytes_data[-1:]

            continue


        # --------------------------------------------------
        # Find JPEG END marker AFTER START
        # FF D9
        # --------------------------------------------------

        b = bytes_data.find(
            b'\xff\xd9',
            a + 2
        )


        # --------------------------------------------------
        # JPEG END not found
        # --------------------------------------------------

        if b == -1:

            # Keep data from JPEG start.
            # The remaining JPEG data will arrive
            # in the next network chunk.

            bytes_data = bytes_data[a:]

            continue


        # --------------------------------------------------
        # Extract complete JPEG
        # --------------------------------------------------

        jpg = bytes_data[
            a:b + 2
        ]


        # --------------------------------------------------
        # Remove processed JPEG
        # --------------------------------------------------

        bytes_data = bytes_data[
            b + 2:
        ]


        # --------------------------------------------------
        # Check JPEG size
        # --------------------------------------------------

        if len(jpg) < 100:

            continue


        # --------------------------------------------------
        # Decode JPEG
        # --------------------------------------------------

        try:

            frame = cv2.imdecode(
                np.frombuffer(
                    jpg,
                    dtype=np.uint8
                ),
                cv2.IMREAD_COLOR
            )

        except cv2.error:

            continue


        # --------------------------------------------------
        # Check decoded frame
        # --------------------------------------------------

        if frame is None:

            continue


        frame_count += 1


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


            # --------------------------------------------------
            # Determine face shape
            # --------------------------------------------------

            face_shape = classify_face_shape(
                landmarks
            )


            # --------------------------------------------------
            # Recommend glasses
            # --------------------------------------------------

            glasses = recommend_glasses(
                face_shape
            )


            # --------------------------------------------------
            # Display face shape
            # --------------------------------------------------

            cv2.putText(
                frame,
                "Face Shape: " + face_shape,
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2
            )


            # --------------------------------------------------
            # Display recommendation title
            # --------------------------------------------------

            cv2.putText(
                frame,
                "Recommended Frames:",
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.60,
                (255, 255, 0),
                2
            )


            # --------------------------------------------------
            # Display recommendation
            # --------------------------------------------------

            cv2.putText(
                frame,
                glasses,
                (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2
            )


            # ==================================================
            # DRAW FACIAL LANDMARKS
            # ==================================================

            height, width, _ = frame.shape


            for landmark in landmarks:

                x = int(
                    landmark.x * width
                )

                y = int(
                    landmark.y * height
                )


                # Only draw points inside frame

                if (
                    0 <= x < width
                    and 0 <= y < height
                ):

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
        # DISPLAY FRAME
        # ==================================================

        cv2.imshow(
            "AI Face Shape & Eyeglass Recommendation",
            frame
        )


        # ==================================================
        # PRESS Q TO EXIT
        # ==================================================

        key = cv2.waitKey(1) & 0xFF


        if key == ord('q'):

            print()
            print("Stopping program...")

            break


except KeyboardInterrupt:

    print()
    print("Program interrupted by user.")


except Exception as error:

    print()
    print("------------------------------------------")
    print("UNEXPECTED ERROR")
    print("------------------------------------------")
    print(error)


finally:

    # ======================================================
    # CLEANUP
    # ======================================================

    try:

        stream.close()

    except Exception:

        pass


    landmarker.close()

    cv2.destroyAllWindows()

    print()
    print("------------------------------------------")
    print("Program stopped.")
    print("------------------------------------------")