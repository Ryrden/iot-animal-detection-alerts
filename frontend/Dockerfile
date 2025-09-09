# Build stage
FROM oven/bun:1 AS builder

WORKDIR /app

COPY package.json bun.lock ./
RUN bun install

COPY . .
RUN bun run build

# Run stage
FROM oven/bun:1-slim

WORKDIR /app

COPY --from=builder /app/dist ./dist

EXPOSE 8080

CMD ["bun", "run", "preview", "--port", "8080"]
