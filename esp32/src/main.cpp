#include "WebServer.h"
#include "WiFi.h"
#include "esp32cam.h"

const char* WIFI_SSID = "LASDPC-LAB";
const char* WIFI_PASS = "******";

const char* URL_STREAM = "/stream";
const char* URL_SNAP   = "/snap";

uint8_t FRAMERATE = 12;

WebServer server(80);

void handleStream() {
  WiFiClient client = server.client();
  client.setTimeout(2000);

  server.sendContent(
    "HTTP/1.1 200 OK\r\n"
    "Access-Control-Allow-Origin: *\r\n"
    "Cache-Control: no-store, no-cache, must-revalidate, max-age=0\r\n"
    "Pragma: no-cache\r\n"
    "Connection: close\r\n"
    "Content-Type: multipart/x-mixed-replace; boundary=frame\r\n\r\n"
  );

  static char head[128];
  const uint32_t frameInterval = 1000 / FRAMERATE;
  uint32_t last = millis();

  while (client.connected()) {
    uint32_t now = millis();
    if (now - last < frameInterval) { delay(1); yield(); continue; }
    last = now;

    auto frame = esp32cam::capture();
    if (!frame) { delay(5); continue; }

    size_t sz = frame->size();
    int n = snprintf(head, sizeof(head),
      "--frame\r\n"
      "Content-Type: image/jpeg\r\n"
      "Content-Length: %lu\r\n\r\n",
      (unsigned long)sz);

    if (client.write((const uint8_t*)head, n) != n) break;
    if (!frame->writeTo(client)) break;
    if (client.write((const uint8_t*)"\r\n", 2) != 2) break;
    yield();
  }
}

void handleSnap() {
  auto frame = esp32cam::capture();
  if (!frame) {
    server.send(503, "text/plain", "Camera capture failed");
    return;
  }
  server.setContentLength(frame->size());
  server.send(200, "image/jpeg");
  frame->writeTo(server.client());
}

void initCamera() {
  using namespace esp32cam;
  Config cfg;
  cfg.setPins(pins::AiThinker);

  cfg.setResolution(Resolution::find(640, 480));
  cfg.setBufferCount(psramFound() ? 2 : 1);
  cfg.setJpeg(72);

  if (!Camera.begin(cfg)) {
    Serial.println("Camera.begin failed");
    cfg.setResolution(Resolution::find(320, 240));
    cfg.setBufferCount(1);
    cfg.setJpeg(80);
    if (!Camera.begin(cfg)) {
      Serial.println("Camera fatal error");
      while (true) { delay(1000); }
    }
  }
}

void initWifi() {
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.printf("Conectando WiFi com SSID: %s\n", WIFI_SSID);
  while (WiFi.status() != WL_CONNECTED) { delay(200); Serial.print("."); }
  Serial.printf("\nIP: %s\n", WiFi.localIP().toString().c_str());
  Serial.printf("MJPEG:  http://%s%s\n", WiFi.localIP().toString().c_str(), URL_STREAM);
  Serial.printf("SNAP:   http://%s%s\n", WiFi.localIP().toString().c_str(), URL_SNAP);
}

void initServer() {
  server.on(URL_STREAM, HTTP_GET, handleStream);
  server.on(URL_SNAP,   HTTP_GET, handleSnap);
  server.begin();
}

void setup() {
  Serial.begin(115200);
  delay(200);
  initWifi();
  initCamera();
  initServer();
}

void loop() {
  server.handleClient();
  yield();
}
