from ultralytics import YOLO
from PIL import Image, ImageFilter
import io
import numpy as np
import random
import cv2

model = YOLO("yolov8m-face.pt") 

def face_detection_blur(data_stream, blur_radius=20, conf_threshold=0.5):    
    img_open = Image.open(data_stream).convert("RGB")

    rotations = 0

    for rotations in range(4):
        np_image = np.array(img_open)

        results = model(np_image)[0]

        boxes = []
        for r in results.boxes:
            conf = float(r.conf)
            if conf >= conf_threshold:
                x1, y1, x2, y2 = r.xyxy[0].cpu().numpy().astype(int)
                boxes.append((x1, y1, x2, y2))

        if boxes:
            for (x1, y1, x2, y2) in boxes:
                region = img_open.crop((x1, y1, x2, y2))
                blurred = region.filter(ImageFilter.GaussianBlur(blur_radius))
                img_open.paste(blurred, (x1, y1))
            break

        img_open = img_open.rotate(90, expand=True)
        rotations += 1

    img_open = img_open.rotate(-90 * rotations, expand=True)

    output_stream = io.BytesIO()
    img_open.save(output_stream, format="JPEG")
    output_stream.seek(0)

    return output_stream


def annotate_image(frame, detections):
    annotated = frame.copy()

    colors = {}

    for det in detections:
        label = det["label"]
        conf = det["confidence"]
        x1, y1, x2, y2 = map(int, det["bbox"])

        if label not in colors:
            colors[label] = (random.randint(30, 180),
                            random.randint(30, 180),
                            random.randint(30, 180))
        color = colors[label]

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

        text = f"{label} {conf:.2f}"

        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        cv2.rectangle(annotated, (x1, y1 - th - 10), (x1 + tw, y1), color, -1)

        cv2.putText(annotated, text, (x1 + 6, y1 - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    return annotated


def is_blurry(image, threshold=80.0):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    return variance < threshold


def is_too_dark(image, threshold=50):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    mean_intensity = gray.mean()
    return mean_intensity < threshold