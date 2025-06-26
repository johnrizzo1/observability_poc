# Observability Stack Deployment Guide

## Quick Start

1. **Add Helm repositories:**
```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
```

2. **Install dependencies:**
```bash
cd infrastructure/k8s/observability-stack
helm dependency update
```

3. **Deploy the stack:**
```bash
helm install observability-stack . \
  --namespace observability \
  --create-namespace
```

## Verification

### Check deployment status:
```bash
kubectl get pods -n observability
kubectl get services -n observability
kubectl get ingress -n observability
```

### Access services:
- **Grafana**: http://grafana.local (admin/admin)
- **Prometheus**: http://prometheus.local
- **Pyroscope**: http://pyroscope.local
- **Mimir**: http://mimir.local

### Add to /etc/hosts for local access:
```
127.0.0.1 grafana.local prometheus.local pyroscope.local mimir.local loki.local tempo.local
```

## Key Features Implemented

### ✅ Complete Observability Stack
- **Metrics**: Prometheus + Mimir (long-term storage)
- **Logs**: Loki + Promtail (collection)
- **Traces**: Tempo (distributed tracing)
- **Profiles**: Pyroscope + Alloy (continuous profiling)
- **Visualization**: Grafana (unified dashboard)

### ✅ Kubernetes-Native Service Discovery
- Alloy discovers pods with labels:
  - `profiling.enabled=true` (Python services)
  - `profiling.nodejs=true` (Node.js services)
- Prometheus scrapes services via Kubernetes service discovery
- Proper RBAC permissions for service discovery

### ✅ Configuration Management
- All configuration files managed as ConfigMaps
- Centralized observability configs in `observability-configs-configmap.yaml`
- Custom Prometheus configuration with Kubernetes service discovery

### ✅ Ingress Access
- Traefik ingress controller support
- All web interfaces accessible via ingress
- Proper service routing and load balancing

## Troubleshooting

### Check Alloy logs:
```bash
kubectl logs -n observability deployment/observability-stack-alloy
```

### Check Pyroscope connectivity:
```bash
kubectl port-forward -n observability svc/observability-stack-pyroscope 4040:4040
```

### Verify ConfigMaps:
```bash
kubectl get configmaps -n observability
kubectl describe configmap observability-stack-observability-configs -n observability
```

## Uninstall

```bash
helm uninstall observability-stack -n observability
kubectl delete namespace observability