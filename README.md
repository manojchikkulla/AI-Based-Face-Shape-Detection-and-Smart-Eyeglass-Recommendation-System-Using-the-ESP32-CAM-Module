# AI-Based Face Shape Detection and 3D Smart Eyeglass Recommendation System Using ESP32-CAM

An AI-powered smart eyeglass recommendation system that detects human face shapes using computer vision and recommends a suitable eyeglass frame. The system uses an ESP32-CAM to capture live facial images and Python, OpenCV, MediaPipe, and Flask to process the images and provide a virtual eyeglass try-on experience through a web interface.

---

## 📌 Project Overview

Choosing eyeglasses that suit a person's face shape can be difficult. This project aims to simplify that process by automatically detecting facial features, identifying the face shape, and allowing users to try different eyeglass frame styles virtually.

The ESP32-CAM captures the user's face and transmits the live video stream over Wi-Fi to a Python application running on a computer. MediaPipe detects facial landmarks, and the application analyzes facial measurements to classify the face shape.

After capturing a photo, the user can preview virtual eyeglasses and customize their appearance by changing the frame colour, size, and thickness.

## 🎯 Objectives

- Capture facial images using the ESP32-CAM module.
- Detect facial landmarks using MediaPipe.
- Identify face shapes using facial measurements.
- Recommend suitable eyeglass frame styles.
- Provide a web-based virtual eyeglass try-on interface.
- Allow users to capture a photo and preview eyeglasses.
- Customize frame colour, size, and thickness.
- Display face shape and head-pose information.

## 🛠️ Technologies Used

| Category | Technology |
|---|---|
| Hardware | ESP32-CAM |
| Programming Language | Python |
| Computer Vision | OpenCV |
| Facial Landmark Detection | MediaPipe |
| Numerical Processing | NumPy |
| Web Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Communication | Wi-Fi |
| Development Environment | Visual Studio Code |
| Firmware Development | Arduino IDE |

## 🔩 Hardware Requirements

- ESP32-CAM module
- ESP32-CAM-MB programmer board
- USB cable
- Computer or laptop
- Wi-Fi network
- Suitable power supply

## 💻 Software Requirements

- Windows / Linux computer
- Python
- Visual Studio Code
- Arduino IDE
- ESP32 board package for Arduino IDE
- Required Python libraries
- MediaPipe face landmark model

## ⚙️ System Architecture

```text
             USER
               |
               v
          ESP32-CAM
               |
          Wi-Fi Stream
               |
               v
        Python Application
               |
               v
          OpenCV
       Image Processing
               |
               v
           MediaPipe
      Facial Landmark Detection
               |
               v
       Face Shape Detection
               |
               v
      Eyeglass Recommendation
               |
               v
       Virtual Glasses Overlay
               |
               v
          Flask Server
               |
               v
        Web Application
               |
       +-------+-------+
       |               |
       v               v
   Live Camera     Captured Photo
                       |
                       v
              Glasses Customization
                       |
                       v
              Final Virtual Preview
```

## 🔍 Working Principle

The project works through the following stages:

### 1. Image Acquisition Using ESP32-CAM

The ESP32-CAM captures the user's face and provides a live MJPEG video stream through Wi-Fi.

The Python application connects to the ESP32-CAM stream using the configured URL.

### 2. Live Video Processing

The Flask backend receives the video stream using the Python Requests library.

OpenCV extracts individual JPEG frames and converts them into images for further processing.

A background camera worker continuously updates the latest available camera frame.

### 3. Facial Landmark Detection

MediaPipe Face Landmarker detects important facial landmarks.

The system uses selected landmark points to measure:

- Forehead width
- Cheekbone width
- Jaw width
- Face height
- Eye positions

These measurements help determine the user's face shape.

### 4. Face Shape Classification

The application calculates facial measurements using the detected landmarks and compares their ratios.

The system classifies the face into the following categories:

| Face Shape | Description |
|---|---|
| Oval | Face length is greater than its width, with balanced proportions. |
| Round | Face has relatively similar width and height proportions. |
| Square | Forehead, cheeks, and jaw have relatively similar widths. |
| Heart | Forehead is wider than the jaw. |
| Diamond | Cheekbones are wider than the forehead and jaw. |
| Oblong | Face is comparatively longer than its width. |

The classification is based on the measurement thresholds implemented in the Python program.

### 5. Eyeglass Recommendation

After identifying the face shape, the system provides an eyeglass frame recommendation.

The recommendation concept is:

| Face Shape | Suggested Frame Style |
|---|---|
| Oval | Rectangle |
| Round | Wayfarer |
| Square | Round |
| Heart | Cat-Eye |
| Diamond | Oval |
| Oblong | Oversized |

The current web application displays a thin rounded metal-style virtual frame.

### 6. Head Pose Estimation

The application estimates head orientation using facial landmark positions.

It calculates:

- **Yaw:** Left and right head orientation.
- **Pitch:** Up and down head orientation.
- **Roll:** Head tilt.

The estimated values are displayed in the detection results section.

### 7. Photo Capture and Virtual Try-On

The user can capture a photo through the web interface.

After capturing:

1. The original camera frame is saved.
2. MediaPipe detects facial landmarks in the captured image.
3. Face shape and head-pose information are calculated.
4. Virtual eyeglasses are drawn around the eye region.
5. The processed image is displayed on the webpage.

The live camera preview does not display glasses before photo capture.

### 8. Eyeglass Customization

The user can customize the virtual eyeglasses through the webpage.

Available customization features:

- Change frame colour.
- Increase or decrease frame size.
- Increase or decrease frame thickness.
- Reset size and thickness to their default values.

Available frame colours:

- Black
- Brown
- Blue
- Red
- Gold
- Silver
- Transparent-style grey

The backend uses high-resolution rendering and image resizing to support finer frame thickness adjustments.

---

## 📂 Project Folder Structure

The project should be organized as follows:

```text
3D_PROJECT/
│
├── models/
│   └── face_landmarker.task
│
├── templates/
│   └── index_3d.html
│
├── static/
│   └── style_3d.css
│
├── config.py
│
├── web_app_3d.py
│
├── requirements.txt
│
├── .gitignore
│
└── README.md
```

**File descriptions:**

| File | Purpose |
|---|---|
| `web_app_3d.py` | Main Flask application, camera streaming, face detection, face shape classification, head pose estimation, and virtual glasses rendering. |
| `config.py` | Stores the ESP32-CAM stream URL. |
| `index_3d.html` | Webpage interface for live video, captured photo, results, and customization controls. |
| `style_3d.css` | Styles the web application. |
| `face_landmarker.task` | MediaPipe face landmark detection model. |
| `requirements.txt` | Python dependency list. |

## 🚀 Installation and Setup

### Step 1: Clone the Repository

Open the terminal and execute:

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY-NAME.git
```

Navigate into the project folder:

```bash
cd YOUR-REPOSITORY-NAME
```

### Step 2: Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 3: Install Required Libraries

```bash
pip install opencv-python numpy requests flask mediapipe
```

If your Python environment requires a particular compatible package version, install the version supported by that environment.

### Step 4: Configure ESP32-CAM

Open `config.py` and add the ESP32-CAM stream URL:

```python
STREAM_URL = "http://YOUR-ESP32-IP-ADDRESS:81/stream"
```

Replace the example address with the actual ESP32-CAM IP address.

Make sure the computer and ESP32-CAM are connected to the same Wi-Fi network.

### Step 5: Add the MediaPipe Model

Place the MediaPipe face landmark model in the following location:

```text
models/face_landmarker.task
```

The Python application expects this exact relative path.

### Step 6: Run the Application

Start the Flask application:

```bash
python web_app_3d.py
```

Wait until the terminal confirms that the ESP32-CAM is connected and the Flask server has started.

### Step 7: Open the Web Application

Open your browser and visit:

```text
http://127.0.0.1:5000
```

The web application will display the live camera stream and the virtual try-on interface.

---

## 🌐 Flask API Endpoints

The Flask backend provides the following routes:

| Endpoint | Method | Function |
|---|---|---|
| `/` | GET | Loads the main webpage. |
| `/video_3d` | GET | Provides the live ESP32-CAM video stream. |
| `/capture_3d` | GET | Captures a photo and performs face detection. |
| `/captured_3d` | GET | Displays the processed captured photo as a stream. |
| `/result_3d` | GET | Returns face shape, frame, colour, size, thickness, and head-pose results in JSON format. |
| `/change_size` | GET | Increases, decreases, or resets eyeglass size. |
| `/change_thickness` | GET | Increases, decreases, or resets eyeglass thickness. |
| `/change_color` | GET | Changes the eyeglass frame colour. |

## ✨ Key Features

- ESP32-CAM-based wireless image acquisition.
- Real-time camera preview through a Flask webpage.
- AI-based facial landmark detection.
- Automatic face shape classification.
- Eyeglass frame recommendation.
- Head-pose estimation.
- Photo capture for virtual try-on.
- Adjustable frame size.
- Adjustable frame thickness.
- Multiple frame colour options.
- High-resolution eyeglass rendering.
- Web-based user interface.

## 🔮 Future Enhancements

- Implement more advanced 3D eyeglass models.
- Add realistic lens transparency and reflections.
- Support additional eyeglass frame designs.
- Improve face shape classification accuracy using machine learning.
- Add more accurate 3D head-pose tracking.
- Implement live virtual try-on without requiring photo capture.
- Develop a mobile-friendly application.
- Add a database to save user preferences and previous recommendations.

## 🎓 Applications

- Online eyewear shopping.
- Optical stores.
- Virtual eyeglass fitting systems.
- Smart retail applications.
- AI-based facial analysis.
- Personalized eyeglass recommendations.

## ⚠️ Important Notes

- The ESP32-CAM and computer must be connected to the same Wi-Fi network.
- Update the stream URL whenever the ESP32-CAM IP address changes.
- Keep the MediaPipe model in the correct folder.
- The current virtual glasses are computer-generated overlays aligned using facial landmarks; they are not physical 3D eyeglass models.
- The Flask development server is configured for local access. Additional security and deployment configuration are required before exposing it publicly.
- Do not upload private Wi-Fi credentials or sensitive information to GitHub.

---

## ⭐ Acknowledgements

- OpenCV
- MediaPipe
- Flask
- NumPy
- Espressif Systems

If you find this project useful, consider giving the repository a ⭐ on GitHub.
