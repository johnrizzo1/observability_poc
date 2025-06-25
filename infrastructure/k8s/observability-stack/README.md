# Observability Stack Helm Chart

This Helm chart deploys a complete observability stack including:
- Grafana (visualization)
- Prometheus (metrics)
- Loki (logs)
- Tempo (distributed tracing)
- Mimir (long-term metrics storage)
- Pyroscope (continuous profiling)
- Promtail (log collection)
- Alloy (profiling collection)

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- Traefik ingress controller (for ingress access)

## Installation

1. Add the required Helm repositories:
```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
```

2. Install the chart dependencies:
```bash
cd infrastructure/k8s/observability-stack
helm dependency update
```

3. Install the observability stack:
```bash
helm install observability-stack . \
  --namespace observability \
  --create-namespace
```

## Configuration

The chart can be configured by modifying `values.yaml`. Key configuration options:

- `global.storageClass`: Storage class for persistent volumes (default: uses cluster default)
- `global.namespace`: Namespace to deploy to (default: observability)
- Individual component configurations under their respective sections

## Access

Once deployed, services can be accessed via the following ingress hosts:
- Grafana: http://grafana.local
- Prometheus: http://prometheus.local
- Loki: http://loki.local
- Tempo: http://tempo.local
- Mimir: http://mimir.local
- Pyroscope: http://pyroscope.local

For local development, add these entries to your `/etc/hosts` file:
```
127.0.0.1 grafana.local prometheus.local loki.local tempo.local mimir.local pyroscope.local
```

## Default Credentials

- Grafana: admin/admin

## Uninstallation

```bash
helm uninstall observability-stack -n observability
kubectl delete namespace observability
```