#!/usr/bin/env bash
# =============================================================================
# Create GCP Secret Manager secrets for CookingPlanner
# Run ONCE per project before deploying
# =============================================================================
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:?Set GCP_PROJECT_ID env var}"

echo "▶ Creating Secret Manager secrets in project: ${PROJECT_ID}"

# ── Generate a strong SECRET_KEY if not provided ──────────────────────────────
SECRET_KEY="${APP_SECRET_KEY:-$(python3 -c 'import secrets; print(secrets.token_hex(32))')}"

echo -n "${SECRET_KEY}" | gcloud secrets create cooking-planner-secret-key \
  --project="${PROJECT_ID}" \
  --replication-policy="automatic" \
  --data-file=-

echo "▶ Created secret: cooking-planner-secret-key"

# ── DATABASE_URL ──────────────────────────────────────────────────────────────
# Cloud SQL via unix socket path used inside Cloud Run
# Format: postgresql+asyncpg://USER:PASS@/DBNAME?host=/cloudsql/PROJECT:REGION:INSTANCE
DB_URL="${DATABASE_URL:?Set DATABASE_URL for Cloud SQL}"

echo -n "${DB_URL}" | gcloud secrets create cooking-planner-db-url \
  --project="${PROJECT_ID}" \
  --replication-policy="automatic" \
  --data-file=-

echo "▶ Created secret: cooking-planner-db-url"
echo ""
echo "✅ Secrets created. Grant your Cloud Run service account access:"
echo "   gcloud secrets add-iam-policy-binding cooking-planner-secret-key \\"
echo "     --member='serviceAccount:YOUR_SA@${PROJECT_ID}.iam.gserviceaccount.com' \\"
echo "     --role='roles/secretmanager.secretAccessor'"
echo ""
echo "   (Repeat for cooking-planner-db-url)"
