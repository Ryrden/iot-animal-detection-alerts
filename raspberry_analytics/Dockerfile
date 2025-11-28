FROM ultralytics/ultralytics:latest
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py image_processing.py http_frame_receiver.py bytetrack.yaml ./
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Cria pasta e copia modelos
RUN mkdir -p /app/models
COPY models/yolov8m.pt models/yolov8m-face.pt /app/models/

VOLUME /app/models
EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["python", "-u", "main.py"]