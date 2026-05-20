#!/bin/bash
# ============================================================================
# scripts/deploy_voice_stack.sh
# One-shot deployment script: dev → staging → prod
#
# Usage:
#   ./scripts/deploy_voice_stack.sh dev      # Local docker-compose
#   ./scripts/deploy_voice_stack.sh staging  # K8s staging namespace
#   ./scripts/deploy_voice_stack.sh prod     # K8s production (Mumbai + SG)
# ============================================================================

set -euo pipefail

ENV=${1:-dev}
NAMESPACE=aibpo
IMAGE_TAG=${IMAGE_TAG:-latest}

echo "🚀 AI BPO Platform — Voice Stack Deployment"
echo "   Environment: $ENV"
echo "   Image tag:   $IMAGE_TAG"
echo ""

deploy_dev() {
    echo "📦 Starting local voice stack..."
    docker-compose -f docker-compose.voice.yml pull
    docker-compose -f docker-compose.voice.yml up -d \
        redis-voice kamailio freeswitch-1 freeswitch-2 livekit

    echo "⏳ Waiting for services..."
    sleep 5

    echo "🔧 Health checks:"
    docker-compose -f docker-compose.voice.yml ps

    echo ""
    echo "✅ Voice infra ready!"
    echo "   Redis:      localhost:6381"
    echo "   Kamailio:   localhost:5060"
    echo "   FreeSWITCH: localhost:5080"
    echo "   LiveKit:    localhost:7880"
    echo ""
    echo "📋 Next: run FastAPI + AI Worker:"
    echo "   uvicorn app.main:app --reload"
    echo "   python -m app.telephony.worker_dispatcher"
}

deploy_k8s() {
    local CONTEXT=$1
    echo "☸️  Deploying to K8s context: $CONTEXT"
    kubectl config use-context $CONTEXT

    # Create namespace if not exists
    kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

    # Apply ConfigMaps
    kubectl apply -f infra/k8s/configmaps.yaml -n $NAMESPACE

    # Apply full stack
    kubectl apply -f infra/k8s/full-stack.yaml -n $NAMESPACE
    kubectl apply -f infra/k8s/voice-stack.yaml -n $NAMESPACE

    # Update image tags
    kubectl set image deployment/fastapi \
        fastapi=aibpo/backend:$IMAGE_TAG -n $NAMESPACE

    kubectl set image deployment/ai-worker \
        ai-worker=aibpo/backend:$IMAGE_TAG -n $NAMESPACE

    # Wait for rollout
    echo "⏳ Waiting for FastAPI rollout..."
    kubectl rollout status deployment/fastapi -n $NAMESPACE --timeout=300s

    echo "⏳ Waiting for AI Worker rollout..."
    kubectl rollout status deployment/ai-worker -n $NAMESPACE --timeout=300s

    # Show status
    echo ""
    echo "📊 Deployment status:"
    kubectl get pods -n $NAMESPACE -l tier=api
    kubectl get pods -n $NAMESPACE -l tier=ai
    kubectl get hpa -n $NAMESPACE
}

deploy_staging() {
    deploy_k8s "aibpo-staging"
    echo ""
    echo "✅ Staging deployed!"
    echo "   URL: https://staging.aibpo.com"
}

deploy_prod() {
    echo "⚠️  Production deployment — are you sure? (yes/no)"
    read -r confirm
    if [[ "$confirm" != "yes" ]]; then
        echo "Aborted."
        exit 0
    fi

    echo "🇮🇳 Deploying Mumbai cluster..."
    deploy_k8s "aibpo-prod-mumbai"

    echo ""
    echo "🇸🇬 Deploying Singapore cluster..."
    deploy_k8s "aibpo-prod-sg"

    echo ""
    echo "✅ Production deployed!"
    echo "   Mumbai:    https://api-in.aibpo.com"
    echo "   Singapore: https://api-sg.aibpo.com"
    echo "   Global:    https://api.aibpo.com (DNS latency routing)"
}

# Register DID after deployment
register_did() {
    local DID=$1
    local API_URL=${2:-http://localhost:8000}
    curl -sf -X POST "$API_URL/api/v1/telephony/did/register" \
        -H "Content-Type: application/json" \
        -d "{\"did\": \"$DID\", \"sip_uri\": \"sip:kamailio:5060\"}" | jq .
}

case $ENV in
    dev)     deploy_dev ;;
    staging) deploy_staging ;;
    prod)    deploy_prod ;;
    did)     register_did "${2}" "${3:-http://localhost:8000}" ;;
    *)       echo "Usage: $0 [dev|staging|prod|did <number> <api-url>]"; exit 1 ;;
esac
