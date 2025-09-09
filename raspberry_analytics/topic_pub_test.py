import time
import argparse
import cv2
from ultralytics import YOLO
import paho.mqtt.publish as publish

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="yolov8n.pt", help="YOLO model path")
    parser.add_argument("--source", type=str, required=True,
                        help="RTSP or HTTP stream URL (ex: rtsp://... or http://...)")
    parser.add_argument("--resolution", type=str, default="640x480", help="Resolution as WIDTHxHEIGHT")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between detections")
    parser.add_argument("--mqtt_broker", type=str, required=True, help="MQTT broker hostname or IP")
    parser.add_argument("--mqtt_topic", type=str, default="icmc/fauna/detections", help="MQTT topic to publish images")
    parser.add_argument("--display", action="store_true", help="Display the video locally")
    parser.add_argument("--mqtt_port", type=int, default=5273, help="MQTT broker port")
    return parser.parse_args()

def send_to_mqtt(frame, broker, topic, mqtt_port):
    # Encode frame as JPEG
    _, buffer = cv2.imencode(".jpg", frame)
    publish.single(topic, payload=buffer.tobytes(), hostname=broker, port=mqtt_port)
    print(f"📤 Sent frame to MQTT topic '{topic}'")

def main():
    args = parse_args()
    model = YOLO(args.model)

    width, height = map(int, args.resolution.split("x"))

    if not (args.source.startswith("rtsp://") or args.source.startswith("http://") or args.source.startswith("https://")):
        print("❌ Error: Source must be an RTSP or HTTP URL")
        return

    cap = cv2.VideoCapture(args.source)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    if not cap.isOpened():
        print(f"❌ Could not open video source: {args.source}")
        return

    print(f"✅ Running detection on source: {args.source}")

    last_time = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Frame grab failed, exiting...")
            break

        current_time = time.time()
        if current_time - last_time >= args.interval:
            last_time = current_time

            # Run YOLO inference
            results = model(frame)
            # Check if any objects were detected
            if results[0].boxes.shape[0] > 0:
                annotated = results[0].plot()
                # Send annotated frame to MQTT
                send_to_mqtt(annotated, broker=args.mqtt_broker, topic=args.mqtt_topic, mqtt_port=args.mqtt_port)
            else:
                print("ℹ️ No detections, skipping MQTT publish")
            
            # Optional: display frame locally
            if args.display:
                display_frame = cv2.resize(annotated, (width, height))
                cv2.imshow("YOLO Detection", display_frame)

        if args.display and cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

