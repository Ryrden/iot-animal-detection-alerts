FROM python:3.11-slim AS build
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /build
COPY consumer/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends supervisor && rm -rf /var/lib/apt/lists/*
COPY --from=build /install /usr/local
COPY consumer/ .
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

RUN find /usr/local -type f -name '*.pyc' -delete \
 && rm -rf /root/.cache

EXPOSE 8001 8002 8554

CMD ["/usr/bin/supervisord"]
