from ultralytics import YOLO
from PIL import Image, ImageFilter
import io
import numpy as np

model = YOLO("yolov8m-face.pt") 

def face_detection_blur(data_stream, blur_radius=20, conf_threshold=0.5):
    data_stream.seek(0)
    
    img_open = Image.open(data_stream).convert("RGB")
    np_image = np.array(img_open)

    results = model(np_image)[0]

    boxes = []
    for r in results.boxes:
        conf = float(r.conf)
        if conf >= conf_threshold:
            x1, y1, x2, y2 = r.xyxy[0].cpu().numpy().astype(int)
            boxes.append((x1, y1, x2, y2))

    for (x1, y1, x2, y2) in boxes:
        region = img_open.crop((x1, y1, x2, y2))
        blurred = region.filter(ImageFilter.GaussianBlur(blur_radius))
        img_open.paste(blurred, (x1, y1))
    
    output_stream = io.BytesIO()
    img_open.save(output_stream, format="JPEG")
    output_stream.seek(0)

    return output_stream