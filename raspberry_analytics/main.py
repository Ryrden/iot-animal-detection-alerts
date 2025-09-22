import time
import argparse
import cv2
import json
from ultralytics import YOLO
import paho.mqtt.publish as publish
from minio import Minio
from datetime import datetime
import uuid
import io



def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="yolov8n.pt", help="YOLO model path")
    parser.add_argument("--source", type=str, required=True, help="RTSP or HTTP stream URL")
    parser.add_argument("--resolution", type=str, default="640x480", help="Resolution as WIDTHxHEIGHT")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between detections")
    parser.add_argument("--mqtt_broker", type=str, default="andromeda.lasdpc.icmc.usp.br", help="MQTT broker hostname or IP")
    parser.add_argument("--mqtt_topic", type=str, default="icmc/fauna/detections", help="MQTT topic to publish metadata")
    parser.add_argument("--mqtt_port", type=int, default=5273, help="MQTT broker port")
    parser.add_argument("--minio_endpoint", type=str, default="andromeda.lasdpc.icmc.usp.br:5373")
    parser.add_argument("--minio_user", type=str, default="minio")
    parser.add_argument("--minio_pass", type=str, default="minio_123")
    parser.add_argument("--bucket", type=str, default="detections")
    return parser.parse_args()

def main():
    args = parse_args()
    model = YOLO(args.model)
    print('ARGS:::::')
    print(args)
    width, height = map(int, args.resolution.split("x"))
    print("I'll try to open the videosource")
    cap = cv2.VideoCapture(args.source)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    if not cap.isOpened():
        print(f"❌ Could not open video source: {args.source}")
        return
    print("Starting minio client")
    
    # MinIO client
    minio_client = Minio(
        args.minio_endpoint,
        access_key=args.minio_user,
        secret_key=args.minio_pass,
        secure=False,
    )
    print('MinIO client criado')
    print('args.bucket', args.bucket)
    print('bucket.exist?', minio_client.bucket_exists(args.bucket))
    if not minio_client.bucket_exists(args.bucket):
        minio_client.make_bucket(args.bucket)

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

            results = model(frame)
            if results[0].boxes.shape[0] > 0:
                annotated = results[0].plot()

                # Generate frame_id
                frame_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid.uuid4())[:8]
                file_name = f"{frame_id}.jpg"

                # Save image to MinIO
                _, buffer = cv2.imencode(".jpg", annotated)
                image_bytes = buffer.tobytes()
                data_stream = io.BytesIO(image_bytes)

                minio_client.put_object(
                    args.bucket,
                    file_name,
                    data=data_stream,
                    length=len(image_bytes),
                    content_type="image/jpeg",
                )
                print(f"📤 Uploaded {file_name} to MinIO bucket '{args.bucket}'")

                # Prepare detection metadata
                detections = []
                for box in results[0].boxes:
                    label = results[0].names[int(box.cls)]
                    conf = float(box.conf)
                    bbox = box.xyxy.tolist()[0]
                    detections.append({
                        "label": label,
                        "confidence": conf,
                        "bbox": bbox
                    })

                payload = {
                    "frame_id": frame_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    "objects": detections,
                    "cam_ip": "10.0.2.17",   # temporary, gotta get it from ESP32
                    "cam_id": 1,
                    "code": 0, # may be removed
                    "image_url_raw": f"/images/{frame_id}"   
                }

                # Publish to MQTT
                publish.single(args.mqtt_topic, json.dumps(payload), hostname=args.mqtt_broker, port=args.mqtt_port)
                print(f"📡 Published detection metadata to {args.mqtt_topic}")
            else:
                print("ℹ️ No detections, skipping upload")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
