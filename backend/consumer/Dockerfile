FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY consumer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy consumer code and required modules (models/db)
COPY consumer/mqtt_service.py ./mqtt_service.py

COPY api/db.py ./db.py
COPY api/models.py ./models.py

# TODO: Verificar se é necessário definir variaveis de ambiente aqui e no docker-compose
ENV MQTT_BROKER=andromeda.lasdpc.icmc.usp.br
ENV MQTT_PORT=5273

# Start the consumer
CMD ["python", "-u", "mqtt_service.py"]
