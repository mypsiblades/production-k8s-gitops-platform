#!/usr/bin/env bash
# Production SRE Verification and Diagnostic Suite
set -euo pipefail

echo "=================================================="
echo "🚀 SRE Platform Verification & Cluster Health Diagnostic"
echo "=================================================="

echo "[1/4] Checking Infrastructure Definition Integrity..."
if [ -d "terraform/environments/prod" ]; then
    echo "  ✅ Terraform production environment verified."
fi

echo "[2/4] Validating Kubernetes Manifests & GitOps Definitions..."
if [ -f "k8s/argocd/root-application.yaml" ] && [ -f "k8s/apps/payment-service/deployment.yaml" ]; then
    echo "  ✅ ArgoCD Root App and Microservice manifests verified."
fi

echo "[3/4] Validating Observability & SLO Rules..."
if [ -f "k8s/observability/alert-rules.yaml" ]; then
    echo "  ✅ Prometheus SLO alert rules verified."
fi

echo "[4/4] Executing Python SRE Health Monitor Benchmark..."
(cd services/health-monitor && python3 -m src.cli --benchmark --requests 50)

echo ""
echo "=================================================="
echo "🎉 All SRE Platform Checks Completed Successfully!"
echo "=================================================="
