FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY consumer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY consumer/ .

# Start the consumer
CMD ["python", "-u", "mqtt_service.py"]
