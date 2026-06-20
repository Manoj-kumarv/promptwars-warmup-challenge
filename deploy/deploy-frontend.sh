#!/usr/bin/env bash
# =============================================================================
# Deploy CookingPlanner Frontend to Cloud Run
# Prerequisites: gcloud CLI authenticated, PROJECT_ID set
# =============================================================================
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:?Set GCP_PROJECT_ID env var}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="cooking-planner-frontend"
IMAGE="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"
BACKEND_URL="${BACKEND_URL:?Set BACKEND_URL to the backend Cloud Run URL}"

echo "▶ Building frontend image with API base URL: ${BACKEND_URL}"
docker build \
  --build-arg "VITE_API_BASE_URL=${BACKEND_URL}" \
  -t "${IMAGE}:latest" \
  ./frontend

echo "▶ Pushing to Container Registry..."
docker push "${IMAGE}:latest"

echo "▶ Deploying to Cloud Run..."
gcloud run deploy "${SERVICE_NAME}" \
  --image="${IMAGE}:latest" \
  --platform=managed \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --allow-unauthenticated \
  --port=8080 \
  --min-instances=0 \
  --max-instances=5 \
  --memory=256Mi \
  --cpu=1

echo "✅ Frontend deployed."
gcloud run services describe "${SERVICE_NAME}" --region="${REGION}" --format="value(status.url)"
