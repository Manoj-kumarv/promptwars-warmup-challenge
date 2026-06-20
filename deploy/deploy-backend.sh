#!/usr/bin/env bash
# =============================================================================
# Deploy CookingPlanner Backend to Cloud Run
# Prerequisites: gcloud CLI authenticated, PROJECT_ID set
# =============================================================================
set -euo pipefail

# ── Config — edit these ───────────────────────────────────────────────────────
PROJECT_ID="${GCP_PROJECT_ID:?Set GCP_PROJECT_ID env var}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="cooking-planner-backend"
IMAGE="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"
DB_CONNECTION_NAME="${CLOUD_SQL_CONNECTION_NAME:?Set CLOUD_SQL_CONNECTION_NAME}"  # e.g. project:region:instance

echo "▶ Building backend image..."
docker build -t "${IMAGE}:latest" ./backend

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
  --max-instances=10 \
  --memory=512Mi \
  --cpu=1 \
  --add-cloudsql-instances="${DB_CONNECTION_NAME}" \
  --set-env-vars="ALLOWED_ORIGINS=${FRONTEND_URL:-https://your-frontend-domain.run.app}" \
  --set-secrets="\
SECRET_KEY=cooking-planner-secret-key:latest,\
DATABASE_URL=cooking-planner-db-url:latest" \
  --service-account="${SERVICE_ACCOUNT_EMAIL:?Set SERVICE_ACCOUNT_EMAIL}"

echo "✅ Backend deployed."
gcloud run services describe "${SERVICE_NAME}" --region="${REGION}" --format="value(status.url)"
