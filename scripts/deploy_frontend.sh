#!/usr/bin/env bash
# Deploy the Streamlit frontend to Google Cloud Run, wired to the deployed backend.
# Usage:
#   export GCP_PROJECT_ID=<your-project-id>
#   export GCP_REGION=us-central1
#   ./scripts/deploy_frontend.sh
set -euo pipefail

: "${GCP_PROJECT_ID:?Set GCP_PROJECT_ID}"
: "${GCP_REGION:=us-central1}"

BACKEND_URL=$(gcloud run services describe superkart-backend \
  --project "$GCP_PROJECT_ID" --region "$GCP_REGION" \
  --platform managed --format 'value(status.url)')
: "${BACKEND_URL:?Backend service not found - deploy the backend first}"

gcloud run deploy superkart-frontend \
  --source frontend \
  --project "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 2 \
  --set-env-vars "BACKEND_URL=$BACKEND_URL" \
  --quiet

FRONTEND_URL=$(gcloud run services describe superkart-frontend \
  --project "$GCP_PROJECT_ID" --region "$GCP_REGION" \
  --platform managed --format 'value(status.url)')

echo "Frontend deployed: $FRONTEND_URL"
