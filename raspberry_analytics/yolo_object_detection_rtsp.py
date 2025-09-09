import argparse
import cv2
from ultralytics import YOLO

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, required=True, help="YOLO model path")
    parser.add_argument("--source", type=str, required=True,
                        help="RTSP or HTTP stream URL (ex: rtsp://... ou http://...)")
    parser.add_argument("--resolution", type=str, default="640x480", help="Resolution as WIDTHxHEIGHT")
    return parser.parse_args()

def main():
    args = parse_args()
    model = YOLO(args.model)

    # Parse resolution
    width, height = map(int, args.resolution.split("x"))

    # Check if source starts with rtsp:// or http://
    if not (args.source.startswith("rtsp://") or args.source.startswith("http://") or args.source.startswith("https://")):
        print("❌ Error: Source must be an RTSP or HTTP URL")
        return

    cap = cv2.VideoCapture(args.source)

    # Apply resolution if possible
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    if not cap.isOpened():
        print(f"❌ Could not open video source: {args.source}")
        print("⚠️ Make sure the URL is correct and the stream is accessible")
        return

    print(f"✅ Running detection on source: {args.source}")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Frame grab failed, exiting...")
            break

        # Run inference
        results = model(frame)

        # Draw results
        annotated = results[0].plot()

        # Resize display to avoid huge window
        display_frame = cv2.resize(annotated, (width, height))
        cv2.imshow("YOLO Detection", display_frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

