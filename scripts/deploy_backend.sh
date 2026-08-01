#!/usr/bin/env bash
# Deploy the Flask backend to Google Cloud Run.
# Prerequisites:
#   - gcloud CLI authenticated (gcloud auth login) and project set
#   - superkart_sales_prediction_model_v1_0.joblib present in backend/
# Usage:
#   export GCP_PROJECT_ID=<your-project-id>
#   export GCP_REGION=us-central1
#   ./scripts/deploy_backend.sh
set -euo pipefail

: "${GCP_PROJECT_ID:?Set GCP_PROJECT_ID}"
: "${GCP_REGION:=us-central1}"

if [ ! -f backend/superkart_sales_prediction_model_v1_0.joblib ]; then
  echo "ERROR: model file missing in backend/. Run the notebook to generate it first." >&2
  exit 1
fi

gcloud run deploy superkart-backend \
  --source backend \
  --project "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 1 \
  --max-instances 2 \
  --quiet

BACKEND_URL=$(gcloud run services describe superkart-backend \
  --project "$GCP_PROJECT_ID" --region "$GCP_REGION" \
  --platform managed --format 'value(status.url)')

echo "Backend deployed: $BACKEND_URL"
