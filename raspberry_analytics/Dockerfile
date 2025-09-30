FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY raspberry_analytics/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY raspberry_analytics/ .

# Start the consumer
CMD ["python", "-u", "main.py"]
