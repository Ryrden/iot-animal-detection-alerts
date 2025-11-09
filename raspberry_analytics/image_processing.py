from ultralytics import YOLO
from PIL import Image, ImageFilter
import io
import numpy as np
import random
import cv2
import logging
import os

logger = logging.getLogger(__name__)

FACE_MODEL_PATH = os.path.join(os.path.dirname(__file__), "yolov8m-face.pt")
model = YOLO("/app/models/yolov8m-face.pt")  # Ultralytics baixa automaticamente se não existir

def face_detection_blur(data_stream, blur_radius=20, conf_threshold=0.3):
    img_open = Image.open(data_stream).convert("RGB")

    rotations = 0
    faces_found = 0

    for rotations in range(4):
        np_image = np.array(img_open)

        results = model(np_image, verbose=False)[0]

        boxes = []
        for r in results.boxes:
            conf = float(r.conf)
            if conf >= conf_threshold:
                x1, y1, x2, y2 = r.xyxy[0].cpu().numpy().astype(int)
                boxes.append((x1, y1, x2, y2))

        if boxes:
            faces_found = len(boxes)
            logger.info(f"😶 Detected {faces_found} face(s), applying blur")
            for (x1, y1, x2, y2) in boxes:
                region = img_open.crop((x1, y1, x2, y2))
                blurred = region.filter(ImageFilter.GaussianBlur(blur_radius))
                img_open.paste(blurred, (x1, y1))
            break

        img_open = img_open.rotate(90, expand=True)
        rotations += 1

    if faces_found == 0:
        logger.warning("⚠️ No faces detected for blurring (person in frame but no face found)")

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
    """Detecta se a imagem está borrada usando variância do Laplaciano"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    is_blur = variance < threshold
    logger.debug(f"Blur check: variance={variance:.2f}, threshold={threshold}, is_blurry={is_blur}")
    return is_blur


def is_too_dark(image, threshold=50):
    """Detecta se a imagem está muito escura"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    mean_intensity = gray.mean()
    is_dark = mean_intensity < threshold
    logger.debug(f"Darkness check: mean_intensity={mean_intensity:.2f}, threshold={threshold}, is_dark={is_dark}")
    return is_dark


def calculate_image_quality_score(image):
    """
    Calcula score de qualidade da imagem considerando:
    - Nitidez (laplacian variance) - peso 0.6
    - Brilho adequado - peso 0.4
    Retorna score de 0 a 100
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Nitidez (laplacian variance)
    sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
    sharpness_score = min(100, (sharpness / 100.0) * 100)  # Normaliza para 0-100
    
    # Brilho (penaliza muito escuro ou muito claro)
    brightness = gray.mean()
    # Ideal é entre 80-170, fora disso penaliza
    if 80 <= brightness <= 170:
        brightness_score = 100
    elif brightness < 80:
        brightness_score = (brightness / 80.0) * 100
    else:  # > 170 (muito claro/estourado)
        brightness_score = max(0, 100 - ((brightness - 170) / 85.0) * 100)
    
    # Score final ponderado
    quality_score = (sharpness_score * 0.6) + (brightness_score * 0.4)
    
    logger.debug(f"Quality: sharpness={sharpness:.1f} (score={sharpness_score:.1f}), "
                f"brightness={brightness:.1f} (score={brightness_score:.1f}), "
                f"final_score={quality_score:.1f}")
    
    return quality_score