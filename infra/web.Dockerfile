FROM oven/bun:1-slim AS build
WORKDIR /app

COPY ../frontend/package.json ../frontend/bun.lock* ./
RUN bun install

COPY ../frontend/ ./

ARG VITE_API_URL=/api
ARG VITE_FETCH_METRICS_USE_MOCK=false
ARG VITE_FETCH_DETECTIONS_USE_MOCK=true

ENV VITE_API_URL=$VITE_API_URL \
    VITE_FETCH_METRICS_USE_MOCK=$VITE_FETCH_METRICS_USE_MOCK \
    VITE_FETCH_DETECTIONS_USE_MOCK=$VITE_FETCH_DETECTIONS_USE_MOCK

RUN bun run build

FROM nginx:1.27-alpine
COPY infra/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist /usr/share/nginx/html
