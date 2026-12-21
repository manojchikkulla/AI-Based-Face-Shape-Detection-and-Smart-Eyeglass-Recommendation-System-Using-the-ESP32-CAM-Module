from flask import Flask, render_template, Response, jsonify

import cv2
import numpy as np
import requests
import threading
import time
import math
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from config0 import STREAM_URL


# ============================================================
# FLASK
# ============================================================

app = Flask(__name__)


# ============================================================
# MEDIAPIPE
# ============================================================

MODEL_PATH = "models/face_landmarker.task"


base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)


options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_faces=1,
    min_face_detection_confidence=0.5,
    min_face_presence_confidence=0.5,
    min_tracking_confidence=0.5
)


landmarker = vision.FaceLandmarker.create_from_options(
    options
)


# ============================================================
# CAMERA VARIABLES
# ============================================================

latest_frame = None
latest_jpeg = None

camera_connected = False
camera_method = "Not connected"
camera_error = ""

frame_lock = threading.Lock()


# ============================================================
# CAPTURE
# ============================================================

captured_jpeg = None


# ============================================================
# AI RESULT
# ============================================================

face_detected = False

face_shape = "Not analyzed"

recommended_glasses = "Waiting..."

eye_x = 0.5
eye_y = 0.5

eye_distance = 0.25

eye_angle = 0


# ============================================================
# DISTANCE
# ============================================================

def point_distance(a, b):

    return math.sqrt(
        (a.x - b.x) ** 2 +
        (a.y - b.y) ** 2
    )


# ============================================================
# FACE SHAPE CLASSIFICATION
# ============================================================

def classify_face_shape(landmarks):

    forehead = point_distance(
        landmarks[127],
        landmarks[356]
    )


    cheek = point_distance(
        landmarks[234],
        landmarks[454]
    )


    jaw = point_distance(
        landmarks[172],
        landmarks[397]
    )


    height = point_distance(
        landmarks[10],
        landmarks[152]
    )


    if height <= 0:
        return "Oval"


    if cheek <= 0:
        return "Oval"


    width_height_ratio = cheek / height

    forehead_ratio = forehead / cheek

    jaw_ratio = jaw / cheek


    # ========================================================
    # OBLONG
    # ========================================================

    if width_height_ratio < 0.68:

        return "Oblong"


    # ========================================================
    # DIAMOND
    # ========================================================

    if (
        cheek > forehead * 1.10
        and
        cheek > jaw * 1.10
    ):

        return "Diamond"


    # ========================================================
    # HEART
    # ========================================================

    if (
        forehead_ratio > 0.78
        and
        jaw_ratio < 0.72
    ):

        return "Heart"


    # ========================================================
    # SQUARE
    # ========================================================

    if (
        width_height_ratio >= 0.70
        and
        width_height_ratio <= 0.84
        and
        abs(
            forehead_ratio -
            jaw_ratio
        ) < 0.14
    ):

        return "Square"


    # ========================================================
    # ROUND
    # ========================================================

    if (
        width_height_ratio >= 0.80
        and
        abs(
            forehead_ratio -
            jaw_ratio
        ) < 0.20
    ):

        return "Round"


    # ========================================================
    # OVAL
    # ========================================================

    return "Oval"


# ============================================================
# RECOMMENDATION
# ============================================================

def get_recommendation(shape):

    recommendations = {

        "Oval":
            "Rectangle",

        "Round":
            "Wayfarer",

        "Square":
            "Round",

        "Heart":
            "Cat-Eye",

        "Diamond":
            "Oval",

        "Oblong":
            "Aviator"

    }


    return recommendations.get(
        shape,
        "Rectangle"
    )


# ============================================================
# AI ANALYSIS
# ============================================================

def analyze_image(frame):

    global face_detected
    global face_shape
    global recommended_glasses

    global eye_x
    global eye_y
    global eye_distance
    global eye_angle


    # ========================================================
    # RESET
    # ========================================================

    face_detected = False


    # ========================================================
    # BGR -> RGB
    # ========================================================

    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )


    # ========================================================
    # MEDIAPIPE IMAGE
    # ========================================================

    image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )


    # ========================================================
    # DETECTION
    # ========================================================

    try:

        result = landmarker.detect(
            image
        )

    except Exception as e:

        print(
            "MediaPipe error:",
            repr(e)
        )

        face_shape = "Detection Error"

        recommended_glasses = "Waiting..."

        return False


    # ========================================================
    # NO FACE
    # ========================================================

    if not result.face_landmarks:

        face_shape = "No Face Detected"

        recommended_glasses = "Waiting..."

        return False


    # ========================================================
    # LANDMARKS
    # ========================================================

    landmarks = result.face_landmarks[0]


    face_detected = True


    # ========================================================
    # FACE SHAPE
    # ========================================================

    face_shape = classify_face_shape(
        landmarks
    )


    # ========================================================
    # GLASSES
    # ========================================================

    recommended_glasses = get_recommendation(
        face_shape
    )


    # ========================================================
    # LEFT EYE
    # ========================================================

    left_1 = landmarks[33]

    left_2 = landmarks[133]


    left_x = (
        left_1.x +
        left_2.x
    ) / 2


    left_y = (
        left_1.y +
        left_2.y
    ) / 2


    # ========================================================
    # RIGHT EYE
    # ========================================================

    right_1 = landmarks[362]

    right_2 = landmarks[263]


    right_x = (
        right_1.x +
        right_2.x
    ) / 2


    right_y = (
        right_1.y +
        right_2.y
    ) / 2


    # ========================================================
    # EYE CENTER
    # ========================================================

    eye_x = (
        left_x +
        right_x
    ) / 2


    eye_y = (
        left_y +
        right_y
    ) / 2


    # ========================================================
    # EYE DISTANCE
    # ========================================================

    eye_distance = math.sqrt(

        (right_x - left_x) ** 2
        +
        (right_y - left_y) ** 2

    )


    # ========================================================
    # EYE ANGLE
    # ========================================================

    eye_angle = math.degrees(

        math.atan2(

            right_y - left_y,

            right_x - left_x

        )

    )


    # ========================================================
    # PRINT
    # ========================================================

    print()
    print("======================================")
    print("             AI RESULT")
    print("======================================")

    print(
        "Face Shape       :",
        face_shape
    )

    print(
        "Recommended Frame:",
        recommended_glasses
    )

    print(
        "Eye X            :",
        round(eye_x, 4)
    )

    print(
        "Eye Y            :",
        round(eye_y, 4)
    )

    print(
        "Eye Distance     :",
        round(eye_distance, 4)
    )

    print(
        "Eye Angle        :",
        round(eye_angle, 2)
    )

    print("======================================")


    return True


# ============================================================
# JPEG ENCODER
# ============================================================

def encode_jpeg(frame):

    success, buffer = cv2.imencode(
        ".jpg",
        frame,
        [
            cv2.IMWRITE_JPEG_QUALITY,
            85
        ]
    )


    if not success:

        return None


    return buffer.tobytes()


# ============================================================
# ESP32-CAM RAW MJPEG
# ============================================================

def camera_raw_mjpeg():

    global latest_frame
    global latest_jpeg

    global camera_connected
    global camera_method
    global camera_error


    response = None


    try:

        print()
        print("========================================")
        print("Connecting to ESP32-CAM")
        print(
            "STREAM_URL:",
            repr(STREAM_URL)
        )
        print("========================================")


        response = requests.get(

            STREAM_URL,

            stream=True,

            timeout=(5, 30),

            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "*/*",
                "Connection": "keep-alive"
            }

        )


        response.raise_for_status()


        print()
        print(
            "ESP32-CAM HTTP stream connected."
        )

        print(
            "HTTP Status:",
            response.status_code
        )

        print(
            "Content-Type:",
            response.headers.get(
                "Content-Type",
                "unknown"
            )
        )


        camera_connected = True

        camera_method = "ESP32-CAM MJPEG"

        camera_error = ""


        # ====================================================
        # BUFFER
        # ====================================================

        buffer = b""


        # ====================================================
        # STREAM
        # ====================================================

        for chunk in response.iter_content(
            chunk_size=4096
        ):

            if not chunk:

                continue


            buffer += chunk


            while True:

                # --------------------------------------------
                # JPEG START
                # --------------------------------------------

                start = buffer.find(
                    b"\xff\xd8"
                )


                if start == -1:

                    if len(buffer) > 200000:

                        buffer = buffer[-10000:]


                    break


                if start > 0:

                    buffer = buffer[start:]


                # --------------------------------------------
                # JPEG END
                # --------------------------------------------

                end = buffer.find(
                    b"\xff\xd9",
                    2
                )


                if end == -1:

                    break


                # --------------------------------------------
                # JPEG
                # --------------------------------------------

                jpg = buffer[
                        0:end + 2
                    ]


                buffer = buffer[
                        end + 2:
                    ]


                # --------------------------------------------
                # DECODE
                # --------------------------------------------

                frame = cv2.imdecode(

                    np.frombuffer(
                        jpg,
                        dtype=np.uint8
                    ),

                    cv2.IMREAD_COLOR

                )


                if frame is None:

                    continue


                # --------------------------------------------
                # ENCODE
                # --------------------------------------------

                encoded = encode_jpeg(frame)
 

                if encoded is None:

                    continue


                # --------------------------------------------
                # SAVE
                # --------------------------------------------

                with frame_lock:

                    latest_frame = frame.copy()

                    latest_jpeg = encoded


                camera_connected = True

                camera_method = "ESP32-CAM MJPEG"

                camera_error = ""


    except requests.exceptions.RequestException as e:

        camera_connected = False

        camera_method = "Disconnected"

        camera_error = str(e)


        print()
        print(
            "ESP32-CAM connection error:"
        )

        print(
            repr(e)
        )


    except Exception as e:

        camera_connected = False

        camera_method = "Error"

        camera_error = str(e)


        print()
        print(
            "Camera error:"
        )

        print(
            repr(e)
        )


    finally:

        camera_connected = False


        if response is not None:

            try:

                response.close()

            except Exception:

                pass


    return False


# ============================================================
# CAMERA MANAGER
# ============================================================

def camera_manager():

    global camera_connected
    global camera_method
    global camera_error


    while True:

        try:

            camera_raw_mjpeg()


        except Exception as e:

            camera_connected = False

            camera_method = "Error"

            camera_error = str(e)


            print(
                "Camera manager error:",
                repr(e)
            )


        camera_connected = False


        print()
        print(
            "Camera disconnected."
        )

        print(
            "Reconnecting in 2 seconds..."
        )


        time.sleep(2)


# ============================================================
# LIVE VIDEO
# ============================================================

def generate_frames():

    while True:

        with frame_lock:

            jpeg = latest_jpeg


        if jpeg is None:

            time.sleep(0.05)

            continue


        yield (

            b"--frame\r\n"

            b"Content-Type: image/jpeg\r\n"

            b"Content-Length: "
            +
            str(
                len(jpeg)
            ).encode()
            +
            b"\r\n"

            b"Cache-Control: no-cache\r\n"

            b"\r\n"

            +
            jpeg

            +
            b"\r\n"

        )


        time.sleep(0.03)


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )


# ============================================================
# VIDEO
# ============================================================

@app.route("/video")
def video():

    response = Response(

        generate_frames(),

        mimetype=
            "multipart/x-mixed-replace; boundary=frame"

    )


    response.headers[
        "Cache-Control"
    ] = (
        "no-cache, no-store, must-revalidate"
    )


    response.headers[
        "Pragma"
    ] = "no-cache"


    response.headers[
        "Expires"
    ] = "0"


    return response


# ============================================================
# CAPTURE
# ============================================================

@app.route(
    "/capture",
    methods=["POST"]
)
def capture():

    global captured_jpeg


    # ========================================================
    # WAIT FOR CAMERA FRAME
    # ========================================================

    frame = None

    start_time = time.time()

    max_wait = 5.0


    while (
        time.time() - start_time
        <
        max_wait
    ):

        with frame_lock:

            if latest_frame is not None:

                frame = latest_frame.copy()

                break


        time.sleep(0.05)


    # ========================================================
    # STILL NO FRAME
    # ========================================================

    if frame is None:

        return jsonify({

            "success": False,

            "message":
                "Camera frame is not available. "
                "Please wait for the ESP32-CAM stream."

        }), 503


    # ========================================================
    # AI
    # ========================================================

    success = analyze_image(frame)


    if not success:

        return jsonify({

            "success": False,

            "message":
                "No face detected. "
                "Please look directly at the camera."

        }), 200


    # ========================================================
    # SAVE PHOTO
    # ========================================================

    captured_jpeg = encode_jpeg(frame)


    if captured_jpeg is None:

        return jsonify({

            "success": False,

            "message":
                "Unable to save captured image."

        }), 500


    # ========================================================
    # RESULT
    # ========================================================

    return jsonify({

        "success": True,

        "face_shape":
            face_shape,

        "recommended":
            recommended_glasses,

        "eye_x":
            eye_x,

        "eye_y":
            eye_y,

        "eye_distance":
            eye_distance,

        "eye_angle":
            eye_angle

    })


# ============================================================
# CAPTURED IMAGE
# ============================================================

@app.route("/captured")
def captured():

    if captured_jpeg is None:

        return jsonify({

            "error":
                "No photo captured."

        }), 404


    return Response(

        captured_jpeg,

        mimetype="image/jpeg"

    )


# ============================================================
# RESULT
# ============================================================

@app.route("/result")
def result():

    return jsonify({

        "stream":
            camera_connected,

        "method":
            camera_method,

        "error":
            camera_error,

        "face_detected":
            face_detected,

        "face_shape":
            face_shape,

        "glasses":
            recommended_glasses,

        "eye_x":
            eye_x,

        "eye_y":
            eye_y,

        "eye_distance":
            eye_distance,

        "eye_angle":
            eye_angle

    })


# ============================================================
# CAMERA THREAD
# ============================================================

threading.Thread(

    target=camera_manager,

    daemon=True

).start()


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    print()
    print(
        "================================================"
    )

    print(
        "          AI SMART EYEGLASS SYSTEM"
    )

    print(
        "================================================"
    )

    print()

    print(
        "ESP32-CAM:"
    )

    print(
        repr(STREAM_URL)
    )

    print()

    print(
        "Website:"
    )

    print(
        "http://127.0.0.1:5000"
    )

    print()

    print(
        "================================================"
    )

    print()


    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False,

        threaded=True,

        use_reloader=False

    )