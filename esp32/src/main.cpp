#include "WiFi.h"
#include "esp32cam.h"
#include <PubSubClient.h>

const char* WIFI_SSID = "LASDPC-WIFI";
const char* WIFI_PASS = "******";

// MQTT Configuration (no authentication)
const char* MQTT_BROKER = "andromeda.lasdpc.icmc.usp.br";
const uint16_t MQTT_PORT = 5273;
const char* MQTT_TOPIC = "icmc/fauna/camera/CAM001/frame";

uint8_t FRAMERATE = 12;

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);

unsigned long lastReconnectAttempt = 0;
unsigned long lastFrameTime = 0;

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
  Serial.println("✅ Camera initialized");
}

void initWifi() {
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  
  Serial.printf("Connecting to WiFi: %s\n", WIFI_SSID);
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\n✅ WiFi connected | IP: %s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("\n❌ WiFi connection failed");
    ESP.restart();
  }
}

boolean reconnectMQTT() {
  // Connection without username/password
  if (mqttClient.connect("ESP32-CAM-001")) {
    Serial.println("✅ MQTT connected");
    mqttClient.setBufferSize(65536);  // 64 KB buffer for frames
    return true;
  }
  
  Serial.printf("❌ MQTT connection failed, rc=%d\n", mqttClient.state());
  return false;
}

void publishFrame() {
  auto frame = esp32cam::capture();
  
  if (!frame) {
    Serial.println("⚠️ Frame capture failed");
    return;
  }
  
  size_t frameSize = frame->size();
  
  if (frameSize > mqttClient.getBufferSize()) {
    Serial.printf("❌ Frame too large: %lu > %u bytes\n", 
                  (unsigned long)frameSize, mqttClient.getBufferSize());
    return;
  }
  
  // Publish (QoS 0 = fire-and-forget)
  if (mqttClient.publish(MQTT_TOPIC, frame->data(), frameSize, false)) {
    Serial.printf("✅ Published %lu bytes | Free heap: %u\n", 
                  (unsigned long)frameSize, ESP.getFreeHeap());
  } else {
    Serial.println("❌ MQTT publish failed");
  }
}

void setup() {
  Serial.begin(115200);
  delay(200);
  
  Serial.println("\n\n=== ESP32-CAM MQTT Streamer ===");
  
  initWifi();
  initCamera();
  
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setKeepAlive(60);
  
  Serial.println("🚀 ESP32-CAM ready");
}

void loop() {
  // Maintain MQTT connection
  if (!mqttClient.connected()) {
    unsigned long now = millis();
    if (now - lastReconnectAttempt > 5000) {  // Try every 5s
      lastReconnectAttempt = now;
      Serial.println("🔄 Reconnecting MQTT...");
      if (reconnectMQTT()) {
        lastReconnectAttempt = 0;
      }
    }
  } else {
    mqttClient.loop();
  }
  
  // Publish frames
  unsigned long now = millis();
  if (now - lastFrameTime >= (1000 / FRAMERATE)) {
    lastFrameTime = now;
    
    if (mqttClient.connected()) {
      publishFrame();
    } else {
      Serial.println("⏸️ Skipping frame (MQTT disconnected)");
    }
  }
  
  yield();
}
