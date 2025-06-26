# Observability Stack Helm Chart

This Helm chart deploys a complete observability stack including:
- Grafana (visualization)
- Prometheus (metrics collection)
- Loki (log aggregation)
- Tempo (distributed tracing)
- Mimir (long-term metrics storage)
- Pyroscope (continuous profiling)
- Promtail (log collection)
- Alloy (profiling and metrics collection agent)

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
- `alloy.enabled`: Enable/disable Alloy profiling collection agent (default: true)
- `pyroscope.enabled`: Enable/disable Pyroscope profiling server (default: true)
- `mimir-distributed.enabled`: Enable/disable Mimir long-term storage (default: true)
- Individual component configurations under their respective sections

## Key Differences from Docker Compose

This Helm chart provides equivalent functionality to the docker-compose.yml with these adaptations:

### Service Discovery
- **Docker Compose**: Uses container names (e.g., `pyroscope:4040`)
- **Kubernetes**: Uses service DNS names (e.g., `{{ .Release.Name }}-pyroscope:4040`)

### Configuration Management
- **Docker Compose**: Volume mounts from local files
- **Kubernetes**: ConfigMaps for configuration files

### Networking
- **Docker Compose**: Bridge network
- **Kubernetes**: Service-based networking with ingress for external access

### Profiling Collection
- **Docker Compose**: Alloy discovers containers via Docker socket
- **Kubernetes**: Alloy discovers pods via Kubernetes API with proper RBAC

### Port Mapping
All services maintain the same port mappings as in docker-compose:
- Grafana: 3000
- Prometheus: 9090 (exposed as 9091 in compose)
- Loki: 3100
- Tempo: 3200, 4317, 4318
- Mimir: 9009
- Pyroscope: 4040
- Alloy: 12345

## Access

Once deployed, services can be accessed via the following ingress hosts:
- Grafana: http://grafana.local
- Prometheus: http://prometheus.local
- Loki API: http://loki.local (API only - use Grafana for UI)
- Tempo API: http://tempo.local (API only - use Grafana for UI)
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