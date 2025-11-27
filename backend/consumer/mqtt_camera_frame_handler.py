"""
MQTT Camera Frame Handler
Subscribes to MQTT camera frames and serves them via HTTP MJPEG stream
"""

import os
import time
import logging
from collections import deque
from threading import Lock, Thread
import numpy as np
import cv2
import paho.mqtt.client as mqtt
from flask import Flask, Response

# Configuration
MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
CAMERA_TOPIC = "icmc/fauna/camera/+/frame"
HTTP_PORT = 8554

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Frame buffer
class FrameBuffer:
    def __init__(self, max_frames=30):
        self.frames = deque(maxlen=max_frames)
        self.lock = Lock()
        self.latest_frame = None
        self.frame_count = 0
        
    def add_frame(self, camera_id, jpeg_bytes):
        try:
            # Decode JPEG
            nparr = np.frombuffer(jpeg_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is not None:
                with self.lock:
                    self.latest_frame = frame
                    self.frames.append({
                        "camera_id": camera_id,
                        "frame": frame,
                        "timestamp": time.time()
                    })
                    self.frame_count += 1
                    
                if self.frame_count % 100 == 0:
                    logger.info(f"📊 {self.frame_count} frames received from {camera_id}")
            else:
                logger.warning(f"Failed to decode frame from {camera_id}")
                
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
    
    def get_latest_frame(self):
        with self.lock:
            return self.latest_frame

# Global buffer
frame_buffer = FrameBuffer()

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logger.info("✅ MQTT connected")
        client.subscribe(CAMERA_TOPIC, qos=0)
        logger.info(f"📡 Subscribed to {CAMERA_TOPIC}")
    else:
        logger.error(f"❌ MQTT connection failed: rc={rc}")

def on_message(client, userdata, msg):
    # Extract camera ID from topic: icmc/fauna/camera/CAM001/frame
    topic_parts = msg.topic.split('/')
    camera_id = topic_parts[3] if len(topic_parts) > 3 else "unknown"
    
    logger.debug(f"📥 Frame from {camera_id}: {len(msg.payload)} bytes")
    frame_buffer.add_frame(camera_id, msg.payload)

def on_disconnect(client, userdata, rc):
    logger.warning(f"⚠️ MQTT disconnected: rc={rc}")
    if rc != 0:
        logger.info("Reconnecting...")

# MQTT client thread
def start_mqtt_client():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    
    logger.info(f"Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
    
    while True:
        try:
            client.connect(MQTT_BROKER, MQTT_PORT, 60)
            client.loop_forever()
        except Exception as e:
            logger.error(f"MQTT error: {e}")
            logger.info("Retrying in 5s...")
            time.sleep(5)

# Flask app
app = Flask(__name__)

@app.route('/stream')
def stream():
    """MJPEG stream endpoint"""
    def generate():
        logger.info("📹 Client connected to stream")
        frame_interval = 1.0 / 30  # Max 30 FPS
        last_frame_time = 0
        
        while True:
            now = time.time()
            if now - last_frame_time < frame_interval:
                time.sleep(0.01)
                continue
            
            frame = frame_buffer.get_latest_frame()
            if frame is not None:
                # Encode frame as JPEG
                _, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + 
                       jpeg.tobytes() + 
                       b'\r\n')
                
                last_frame_time = now
            else:
                # No frame yet, wait
                time.sleep(0.1)
    
    return Response(generate(), 
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/snap')
def snap():
    """Single frame snapshot"""
    frame = frame_buffer.get_latest_frame()
    if frame is not None:
        _, jpeg = cv2.imencode('.jpg', frame)
        return Response(jpeg.tobytes(), mimetype='image/jpeg')
    else:
        return "No frame available", 503

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "frames_received": frame_buffer.frame_count,
        "buffer_size": len(frame_buffer.frames)
    }

if __name__ == "__main__":
    # Start MQTT client in background
    mqtt_thread = Thread(target=start_mqtt_client, daemon=True)
    mqtt_thread.start()
    
    logger.info(f"🌐 Starting HTTP server on port {HTTP_PORT}")
    logger.info(f"📺 Stream URL: http://localhost:{HTTP_PORT}/stream")
    
    # Start Flask server
    app.run(host='0.0.0.0', port=HTTP_PORT, threaded=True)
