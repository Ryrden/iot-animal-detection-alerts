FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY consumer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Instalar supervisord
RUN apt-get update && apt-get install -y supervisor && rm -rf /var/lib/apt/lists/*

COPY consumer/ .
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Start the consumer
CMD ["/usr/bin/supervisord"]
