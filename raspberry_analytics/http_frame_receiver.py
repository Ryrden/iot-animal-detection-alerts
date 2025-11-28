"""
HTTP Frame Receiver for ESP32-CAM
Receives JPEG frames via HTTP POST and provides them to the analytics pipeline
"""

import time
import logging
from threading import Lock, Thread
from collections import deque
import numpy as np
import cv2
from flask import Flask, request, jsonify

logger = logging.getLogger(__name__)


class HTTPFrameReceiver:
    """Receives frames via HTTP POST and maintains a buffer"""
    
    def __init__(self, port=7273, max_frames=30):
        self.port = port
        self.max_frames = max_frames
        self.latest_frame = None
        self.frame_lock = Lock()
        self.frame_count = 0
        self.frames_received = 0
        self.last_frame_time = 0
        
        # Flask app
        self.app = Flask(__name__)
        self.app.logger.disabled = True  # Disable Flask default logging
        
        # Setup routes
        self._setup_routes()
        
        # Server thread
        self.server_thread = None
        self.running = False
        
    def _setup_routes(self):
        """Configure Flask routes"""
        
        @self.app.route('/upload', methods=['POST'])
        def upload_frame():
            try:
                # Get raw JPEG bytes from request body
                jpeg_bytes = request.data
                
                if not jpeg_bytes or len(jpeg_bytes) == 0:
                    return jsonify({"error": "No image data"}), 400
                
                # Decode JPEG to numpy array
                nparr = np.frombuffer(jpeg_bytes, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is None:
                    logger.warning(f"Failed to decode frame ({len(jpeg_bytes)} bytes)")
                    return jsonify({"error": "Failed to decode JPEG"}), 400
                
                # Store in buffer
                with self.frame_lock:
                    self.latest_frame = frame
                    self.frames_received += 1
                    self.last_frame_time = time.time()
                
                # Log periodically
                if self.frames_received % 100 == 0:
                    logger.info(f"📊 {self.frames_received} frames received via HTTP POST")
                
                return jsonify({
                    "status": "ok",
                    "frame_count": self.frames_received,
                    "shape": frame.shape
                }), 200
                
            except Exception as e:
                logger.error(f"Error processing frame upload: {e}")
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            with self.frame_lock:
                has_frame = self.latest_frame is not None
                time_since_last = time.time() - self.last_frame_time if self.last_frame_time > 0 else -1
            
            return jsonify({
                "status": "ok",
                "frames_received": self.frames_received,
                "has_frame": has_frame,
                "time_since_last_frame": time_since_last
            }), 200
    
    def start(self):
        """Start HTTP server in background thread"""
        if self.running:
            logger.warning("HTTP receiver already running")
            return
        
        self.running = True
        self.server_thread = Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        logger.info(f"🌐 HTTP frame receiver started on port {self.port}")
        logger.info(f"📺 Upload endpoint: http://0.0.0.0:{self.port}/upload")
    
    def _run_server(self):
        """Run Flask server (blocking)"""
        try:
            # Disable Flask startup messages
            import sys
            import io
            log = logging.getLogger('werkzeug')
            log.setLevel(logging.ERROR)
            
            self.app.run(host='0.0.0.0', port=self.port, threaded=True, use_reloader=False)
        except Exception as e:
            logger.error(f"HTTP server error: {e}")
            self.running = False
    
    def get_latest_frame(self):
        """Get the most recent frame (thread-safe)"""
        with self.frame_lock:
            if self.latest_frame is not None:
                return self.latest_frame.copy()
            return None
    
    def is_receiving(self):
        """Check if frames are being received recently"""
        if self.last_frame_time == 0:
            return False
        return (time.time() - self.last_frame_time) < 10  # 10 seconds timeout
    
    def stop(self):
        """Stop the receiver (Flask doesn't support graceful shutdown easily)"""
        self.running = False
        logger.info("HTTP receiver stopped")


if __name__ == "__main__":
    # Test the receiver
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s'
    )
    
    receiver = HTTPFrameReceiver(port=7273)
    receiver.start()

    try:
        while True:
            time.sleep(1)
            frame = receiver.get_latest_frame()
            if frame is not None:
                logger.info(f"Latest frame shape: {frame.shape}")
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        receiver.stop()
