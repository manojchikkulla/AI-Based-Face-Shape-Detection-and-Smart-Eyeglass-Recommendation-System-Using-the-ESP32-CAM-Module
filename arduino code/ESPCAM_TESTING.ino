


#include <Arduino.h>
#include <WiFi.h>
#include "esp_camera.h"

// ============================================================
// WIFI
// ============================================================

const char *ssid = "wifi name";
const char *password = "wifi password";

// ============================================================
// AI THINKER ESP32-CAM PIN CONFIGURATION
// ============================================================

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5

#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

#define LED_GPIO_NUM       4

// ============================================================
// SERVERS
// ============================================================

WiFiServer server(80);
WiFiServer streamServer(81);

// ============================================================
// CAMERA INITIALIZATION
// ============================================================

bool initCamera()
{
  camera_config_t config;

  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;

  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;

  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;

  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;

  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;

  // JPEG is required for MJPEG streaming
  config.pixel_format = PIXFORMAT_JPEG;

  // Keep QVGA initially for stable streaming
  config.frame_size = FRAMESIZE_QVGA;

  // Lower number = higher quality / larger JPEG
  config.jpeg_quality = 12;

  // ----------------------------------------------------------
  // FRAME BUFFER CONFIGURATION
  // ----------------------------------------------------------

  if (psramFound())
  {
    config.fb_count = 2;
    config.grab_mode = CAMERA_GRAB_LATEST;
    config.fb_location = CAMERA_FB_IN_PSRAM;

    Serial.println("PSRAM FOUND");
    Serial.println("Using 2 camera frame buffers");
    Serial.println("Using CAMERA_GRAB_LATEST");
  }
  else
  {
    config.fb_count = 1;
    config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
    config.fb_location = CAMERA_FB_IN_DRAM;

    Serial.println("PSRAM NOT FOUND");
    Serial.println("Using 1 camera frame buffer");
  }

  // ----------------------------------------------------------
  // CAMERA INIT
  // ----------------------------------------------------------

  Serial.println();
  Serial.println("Initializing camera...");

  esp_err_t err = esp_camera_init(&config);

  if (err != ESP_OK)
  {
    Serial.print("Camera init failed with error 0x");
    Serial.println(err, HEX);

    return false;
  }

  Serial.println("Camera initialization successful!");

  // ----------------------------------------------------------
  // CAMERA SENSOR SETTINGS
  // ----------------------------------------------------------

  sensor_t *s = esp_camera_sensor_get();

  if (s != NULL)
  {
    Serial.print("Camera PID: 0x");
    Serial.println(s->id.PID, HEX);

    Serial.print("Camera VER: 0x");
    Serial.println(s->id.VER, HEX);

    Serial.print("Camera MIDH: 0x");
    Serial.println(s->id.MIDH, HEX);

    Serial.print("Camera MIDL: 0x");
    Serial.println(s->id.MIDL, HEX);

    // Flip image vertically
    s->set_vflip(s, 1);

    // Keep QVGA
    s->set_framesize(s, FRAMESIZE_QVGA);

    Serial.println("Frame size: QVGA 320x240");
  }

  return true;
}

// ============================================================
// SEND CAPTURED IMAGE
// ============================================================

void sendCapture(WiFiClient &client)
{
  Serial.println();
  Serial.println("CAPTURE REQUEST RECEIVED");

  digitalWrite(LED_GPIO_NUM, HIGH);

  delay(100);

  camera_fb_t *fb = esp_camera_fb_get();

  if (fb == NULL)
  {
    Serial.println("CAMERA CAPTURE FAILED");

    digitalWrite(LED_GPIO_NUM, LOW);

    client.println("HTTP/1.1 500 Internal Server Error");
    client.println("Content-Type: text/plain");
    client.println("Connection: close");
    client.println();

    client.println("Camera capture failed");

    return;
  }

  size_t frameLength = fb->len;

  Serial.print("CAPTURE SUCCESS: ");
  Serial.print(frameLength);
  Serial.println(" bytes");

  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: image/jpeg");
  client.print("Content-Length: ");
  client.println(frameLength);
  client.println("Cache-Control: no-cache");
  client.println("Connection: close");
  client.println();

  size_t written = client.write(fb->buf, frameLength);

  esp_camera_fb_return(fb);

  digitalWrite(LED_GPIO_NUM, LOW);

  if (written == frameLength)
  {
    Serial.println("CAPTURE RESPONSE SENT");
  }
  else
  {
    Serial.println("CAPTURE RESPONSE INCOMPLETE");
  }
}

// ============================================================
// SEND LIVE MJPEG STREAM
// ============================================================

void sendStream(WiFiClient &client)
{
  Serial.println();
  Serial.println("================================");
  Serial.println("STREAM REQUEST RECEIVED");
  Serial.println("================================");

  digitalWrite(LED_GPIO_NUM, HIGH);

  // ----------------------------------------------------------
  // CLIENT SETTINGS
  // ----------------------------------------------------------

  client.setTimeout(2000);
  client.setNoDelay(true);

  // ----------------------------------------------------------
  // HTTP STREAM HEADER
  // ----------------------------------------------------------

  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: multipart/x-mixed-replace; boundary=frame");
  client.println("Cache-Control: no-cache");
  client.println("Pragma: no-cache");
  client.println("Connection: close");
  client.println();

  Serial.println("MJPEG stream started");

  unsigned long lastMessage = millis();

  // ----------------------------------------------------------
  // CONTINUOUS STREAM
  // ----------------------------------------------------------

  while (client.connected())
  {
    camera_fb_t *fb = esp_camera_fb_get();

    if (fb == NULL)
    {
      Serial.println("STREAM CAMERA CAPTURE FAILED");

      delay(50);

      continue;
    }

    size_t frameLength = fb->len;

    // --------------------------------------------------------
    // FRAME BOUNDARY
    // --------------------------------------------------------

    client.print("--frame\r\n");

    // --------------------------------------------------------
    // JPEG HEADER
    // --------------------------------------------------------

    client.print("Content-Type: image/jpeg\r\n");

    client.print("Content-Length: ");
    client.print(frameLength);
    client.print("\r\n\r\n");

    // --------------------------------------------------------
    // SEND JPEG DATA
    // --------------------------------------------------------

    size_t written = client.write(fb->buf, frameLength);

    // --------------------------------------------------------
    // RELEASE CAMERA BUFFER
    // --------------------------------------------------------

    esp_camera_fb_return(fb);

    // --------------------------------------------------------
    // CHECK DATA
    // --------------------------------------------------------

    if (written != frameLength)
    {
      Serial.println("STREAM CLIENT WRITE FAILED");

      break;
    }

    // --------------------------------------------------------
    // END OF FRAME
    // --------------------------------------------------------

    client.print("\r\n");

    // --------------------------------------------------------
    // FRAME RATE CONTROL
    // --------------------------------------------------------

    delay(30);

    // --------------------------------------------------------
    // STATUS MESSAGE EVERY 5 SECONDS
    // --------------------------------------------------------

    if (millis() - lastMessage >= 5000)
    {
      Serial.println("STREAM RUNNING");

      lastMessage = millis();
    }
  }

  // ----------------------------------------------------------
  // STREAM STOPPED
  // ----------------------------------------------------------

  digitalWrite(LED_GPIO_NUM, LOW);

  client.stop();

  Serial.println("STREAM STOPPED");
  Serial.println();
}

// ============================================================
// HANDLE NORMAL HTTP REQUEST
// ============================================================

void handleHttpClient(WiFiClient &client)
{
  Serial.println();
  Serial.println("HTTP CLIENT CONNECTED");

  String request = "";

  unsigned long startTime = millis();

  // ----------------------------------------------------------
  // READ HTTP REQUEST
  // ----------------------------------------------------------

  while (client.connected())
  {
    if (millis() - startTime > 2000)
    {
      break;
    }

    if (client.available())
    {
      char c = client.read();

      request += c;

      if (request.endsWith("\r\n\r\n"))
      {
        break;
      }

      startTime = millis();
    }
  }

  Serial.println("HTTP REQUEST:");
  Serial.println(request);

  // ----------------------------------------------------------
  // CAPTURE REQUEST
  // ----------------------------------------------------------

  if (request.indexOf("GET /capture") >= 0)
  {
    sendCapture(client);

    client.stop();

    Serial.println("HTTP CLIENT DISCONNECTED");

    return;
  }

  // ----------------------------------------------------------
  // NORMAL WEBPAGE
  // ----------------------------------------------------------

  String ip = WiFi.localIP().toString();

  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Cache-Control: no-cache");
  client.println("Connection: close");
  client.println();

  client.println("<!DOCTYPE html>");
  client.println("<html>");
  client.println("<head>");
  client.println("<meta charset='UTF-8'>");
  client.println("<title>ESP32-CAM</title>");
  client.println("</head>");

  client.println("<body>");

  client.println("<h1>ESP32-CAM Working</h1>");

  client.println("<p>Camera initialized successfully.</p>");

  client.println("<hr>");

  client.println("<h2>Camera Capture</h2>");

  client.println("<p>");
  client.println("<a href='/capture'>");
  client.println("<button>Capture Image</button>");
  client.println("</a>");
  client.println("</p>");

  client.println("<hr>");

  client.println("<h2>Live Camera Stream</h2>");

  client.print("<p>Stream URL: http://");
  client.print(ip);
  client.println(":81/stream</p>");

  client.print("<p>");
  client.print("<a href='http://");
  client.print(ip);
  client.print(":81/stream'>");
  client.println("<button>Open Camera Stream</button>");
  client.println("</a>");
  client.println("</p>");

  client.println("</body>");
  client.println("</html>");

  delay(10);

  client.stop();

  Serial.println("HTTP CLIENT DISCONNECTED");
}

// ============================================================
// SETUP
// ============================================================

void setup()
{
  Serial.begin(115200);

  delay(1000);

  Serial.println();
  Serial.println("========================================");
  Serial.println("       ESP32-CAM LIVE STREAM TEST");
  Serial.println("========================================");

  // ----------------------------------------------------------
  // LED
  // ----------------------------------------------------------

  pinMode(LED_GPIO_NUM, OUTPUT);

  digitalWrite(LED_GPIO_NUM, LOW);

  // ----------------------------------------------------------
  // CAMERA
  // ----------------------------------------------------------

  if (!initCamera())
  {
    Serial.println();
    Serial.println("========================================");
    Serial.println("CAMERA INITIALIZATION FAILED");
    Serial.println("PROGRAM STOPPED");
    Serial.println("========================================");

    return;
  }

  // ----------------------------------------------------------
  // WIFI
  // ----------------------------------------------------------

  WiFi.setSleep(false);

  Serial.println();
  Serial.print("Connecting to WiFi");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED)
  {
    delay(500);

    Serial.print(".");
  }

  Serial.println();

  Serial.println("WiFi connected");

  Serial.print("ESP32-CAM IP address: ");
  Serial.println(WiFi.localIP());

  // ----------------------------------------------------------
  // START SERVERS
  // ----------------------------------------------------------

  server.begin();

  streamServer.begin();

  Serial.println();
  Serial.println("HTTP server started on port 80");
  Serial.println("Stream server started on port 81");

  Serial.println();

  Serial.print("Open: http://");
  Serial.println(WiFi.localIP());

  Serial.print("Capture: http://");
  Serial.print(WiFi.localIP());
  Serial.println("/capture");

  Serial.print("Stream: http://");
  Serial.print(WiFi.localIP());
  Serial.println(":81/stream");

  Serial.println();

  Serial.println("========================================");
  Serial.println("ESP32-CAM READY");
  Serial.println("========================================");
}

// ============================================================
// LOOP
// ============================================================

void loop()
{
  // ==========================================================
  // NORMAL HTTP SERVER - PORT 80
  // ==========================================================

  WiFiClient client = server.available();

  if (client)
  {
    handleHttpClient(client);
  }

  // ==========================================================
  // STREAM SERVER - PORT 81
  // ==========================================================

  WiFiClient streamClient = streamServer.available();

  if (streamClient)
  {
    Serial.println();
    Serial.println("STREAM CLIENT CONNECTED");

    String request = "";

    unsigned long startTime = millis();

    // --------------------------------------------------------
    // READ STREAM REQUEST
    // --------------------------------------------------------

    while (streamClient.connected())
    {
      if (millis() - startTime > 2000)
      {
        break;
      }

      if (streamClient.available())
      {
        char c = streamClient.read();

        request += c;

        if (request.endsWith("\r\n\r\n"))
        {
          break;
        }

        startTime = millis();
      }
    }

    Serial.println("STREAM REQUEST:");
    Serial.println(request);

    // --------------------------------------------------------
    // STREAM REQUEST
    // --------------------------------------------------------

    if (request.indexOf("GET /stream") >= 0)
    {
      sendStream(streamClient);
    }
    else
    {
      streamClient.println("HTTP/1.1 404 Not Found");
      streamClient.println("Content-Type: text/plain");
      streamClient.println("Connection: close");
      streamClient.println();

      streamClient.println("404 - Stream endpoint not found");

      streamClient.stop();
    }

    Serial.println("STREAM CLIENT DISCONNECTED");
  }

  delay(5);
}