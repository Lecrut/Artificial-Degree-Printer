#!/usr/bin/env bash
# Deploys the gateway (index.mjs) to Cloud Run. Run it in Cloud Shell (gcloud is there), in the VM's project:
#   bash scripts/cloud/gateway/deploy.sh <firebase-project-id>
# Prints the gateway's address: it goes to viewer/.env as NUXT_PUBLIC_GATEWAY.
set -euo pipefail
FIREBASE_PROJECT="${1:?podaj id projektu Firebase (viewer/.env: FIREBASE_PROJECT_ID)}"
REGION=europe-central2
PROJECT=$(gcloud config get-value project 2>/dev/null)
NUMBER=$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')
SA="adk-gateway@$PROJECT.iam.gserviceaccount.com"

gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com compute.googleapis.com
gcloud iam service-accounts describe "$SA" >/dev/null 2>&1 || gcloud iam service-accounts create adk-gateway --display-name "ADK gateway"
# the gateway starts and stops the VM; the default compute account builds the image from source
gcloud projects add-iam-policy-binding "$PROJECT" --member "serviceAccount:$SA" --role roles/compute.instanceAdmin.v1 --condition=None >/dev/null
gcloud projects add-iam-policy-binding "$PROJECT" --member "serviceAccount:$NUMBER-compute@developer.gserviceaccount.com" \
  --role roles/cloudbuild.builds.builder --condition=None >/dev/null

gcloud run deploy adk-gateway --source "$(dirname "$0")" --region "$REGION" --service-account "$SA" \
  --allow-unauthenticated --network default --subnet default --vpc-egress private-ranges-only \
  --timeout 3600 --max-instances 3 --concurrency 1000 --memory 512Mi --set-env-vars "FIREBASE_PROJECT=$FIREBASE_PROJECT"

echo "NUXT_PUBLIC_GATEWAY=$(gcloud run services describe adk-gateway --region "$REGION" --format='value(status.url)')"
