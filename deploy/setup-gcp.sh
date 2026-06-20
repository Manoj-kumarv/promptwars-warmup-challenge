#!/usr/bin/env bash
# =============================================================================
# One-time GCP project setup for CookingPlanner
# Run this before first deploy
# =============================================================================
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:?Set GCP_PROJECT_ID env var}"
REGION="${GCP_REGION:-us-central1}"
DB_INSTANCE="cooking-planner-db"
DB_NAME="planner"
DB_USER="planner"
DB_PASS="${CLOUD_SQL_DB_PASS:?Set CLOUD_SQL_DB_PASS}"
SA_NAME="cooking-planner-sa"

echo "▶ Enabling required GCP APIs..."
gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  secretmanager.googleapis.com \
  cloudresourcemanager.googleapis.com \
  containerregistry.googleapis.com \
  logging.googleapis.com \
  --project="${PROJECT_ID}"

echo "▶ Creating service account: ${SA_NAME}"
gcloud iam service-accounts create "${SA_NAME}" \
  --display-name="CookingPlanner Cloud Run SA" \
  --project="${PROJECT_ID}" || echo "(already exists)"

SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

echo "▶ Granting roles to service account..."
for ROLE in \
  "roles/cloudsql.client" \
  "roles/secretmanager.secretAccessor" \
  "roles/logging.logWriter"; do
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="${ROLE}" --quiet
done

echo "▶ Creating Cloud SQL PostgreSQL 15 instance (this takes ~5 min)..."
gcloud sql instances create "${DB_INSTANCE}" \
  --database-version=POSTGRES_15 \
  --region="${REGION}" \
  --tier=db-f1-micro \
  --storage-type=SSD \
  --storage-size=10GB \
  --no-backup \
  --project="${PROJECT_ID}" || echo "(instance may already exist)"

echo "▶ Creating database and user..."
gcloud sql databases create "${DB_NAME}" --instance="${DB_INSTANCE}" --project="${PROJECT_ID}" || true
gcloud sql users create "${DB_USER}" \
  --instance="${DB_INSTANCE}" \
  --password="${DB_PASS}" \
  --project="${PROJECT_ID}" || true

CONNECTION_NAME=$(gcloud sql instances describe "${DB_INSTANCE}" \
  --project="${PROJECT_ID}" --format="value(connectionName)")

echo ""
echo "✅ GCP setup complete!"
echo ""
echo "Cloud SQL connection name: ${CONNECTION_NAME}"
echo "Service account email:     ${SA_EMAIL}"
echo ""
echo "Next: run setup-secrets.sh with:"
echo "  export DATABASE_URL='postgresql+asyncpg://${DB_USER}:${DB_PASS}@/${DB_NAME}?host=/cloudsql/${CONNECTION_NAME}'"
