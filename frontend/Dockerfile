# ── Build stage ───────────────────────────────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /app

# Install dependencies (layer-cached when package.json unchanged)
COPY package.json package-lock.json* ./
RUN npm ci --prefer-offline

# Copy source and build
COPY . .

# VITE_API_BASE_URL must be set at build time via --build-arg
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}

RUN npm run build

# ── Runtime stage — minimal nginx ─────────────────────────────────────────────
FROM nginx:1.27-alpine AS runtime

# Remove default nginx site
RUN rm -rf /usr/share/nginx/html/*

# Copy built assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Custom nginx config for SPA (all routes → index.html)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Cloud Run uses PORT env var; default 8080
ENV PORT=8080
EXPOSE 8080

# Replace $PORT at runtime before starting nginx
CMD ["/bin/sh", "-c", "sed -i 's/__PORT__/'$PORT'/g' /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"]
