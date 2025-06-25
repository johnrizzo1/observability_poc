# Reference Applications Helm Chart

This Helm chart deploys the Reading Library reference applications consisting of:
- **Library Service**: Python FastAPI backend that integrates with OpenLibrary API
- **WebUI Service**: React frontend with Node.js backend

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- Observability stack deployed (for telemetry data collection)
- Traefik ingress controller (for ingress access)

## Services Architecture

### Library Service
- **Port**: 8000
- **Framework**: Python FastAPI
- **Features**: Book search, metadata retrieval from OpenLibrary
- **Observability**: OpenTelemetry tracing, Prometheus metrics, Pyroscope profiling

### WebUI Service  
- **Port**: 3000
- **Frontend**: React application
- **Backend**: Node.js with Express
- **Features**: Book search UI, API proxy to Library Service
- **Observability**: OpenTelemetry tracing, Prometheus metrics, Pyroscope profiling

## Installation

### Step 1: Build and Push Images

First, build the Docker images and push them to your container registry:

```bash
# Build images locally
make build

# Tag for your registry (replace with your registry)
docker tag observability_poc-library-service:latest your-registry/library-service:latest
docker tag observability_poc-webui-service:latest your-registry/webui-service:latest

# Push to registry
docker push your-registry/library-service:latest
docker push your-registry/webui-service:latest
```

### Step 2: Deploy with Helm

```bash
# Install the chart
helm install reference-apps . \
  --set libraryService.image.repository=your-registry/library-service \
  --set webuiService.image.repository=your-registry/webui-service
```

Or create a custom values file:

```yaml
# custom-values.yaml
libraryService:
  image:
    repository: your-registry/library-service
    tag: v1.0.0

webuiService:
  image:
    repository: your-registry/webui-service  
    tag: v1.0.0
```

```bash
helm install reference-apps . -f custom-values.yaml
```

## Configuration

### Key Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `libraryService.enabled` | Enable Library Service | `true` |
| `webuiService.enabled` | Enable WebUI Service | `true` |
| `libraryService.image.repository` | Library Service image repository | `observability_poc-library-service` |
| `webuiService.image.repository` | WebUI Service image repository | `observability_poc-webui-service` |
| `libraryService.replicaCount` | Number of Library Service replicas | `1` |
| `webuiService.replicaCount` | Number of WebUI Service replicas | `1` |

### Environment Variables

The chart automatically configures observability endpoints to connect with the observability stack:

**Library Service:**
- `OTEL_EXPORTER_OTLP_ENDPOINT`: Tempo endpoint for traces
- `PYROSCOPE_SERVER`: Pyroscope endpoint for profiling  
- `OTEL_SERVICE_NAME`: Service identifier for telemetry

**WebUI Service:**
- `LIBRARY_SERVICE_URL`: Internal URL for Library Service
- `OTEL_EXPORTER_OTLP_ENDPOINT`: Tempo endpoint for traces
- `PYROSCOPE_SERVER_ADDRESS`: Pyroscope endpoint for profiling

### Resource Limits

Resource limits are disabled by default but can be configured:

```yaml
libraryService:
  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi

webuiService:
  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi
```

## Access

### Local Development Access

Configure `/etc/hosts` for local access:
```
127.0.0.1 library.local webui.local
```

Then access:
- WebUI: http://webui.local
- Library API: http://library.local

### Port Forwarding

Alternatively, use port forwarding:
```bash
# WebUI Service
kubectl port-forward svc/reference-apps-webui-service 3000:3000

# Library Service  
kubectl port-forward svc/reference-apps-library-service 8000:8000
```

## Observability Integration

The services are pre-configured with observability instrumentation:

### Metrics Collection
- Prometheus scraping annotations are automatically added
- Metrics endpoints: `/metrics` on both services
- Custom business metrics for request rates, latencies, errors

### Distributed Tracing
- OpenTelemetry auto-instrumentation enabled
- Traces automatically sent to Tempo
- Trace context propagation between services

### Continuous Profiling
- Pyroscope profiling enabled for both services
- Pod labels indicate profiling capabilities
- Automatic profile collection by Alloy

### Structured Logging
- JSON formatted logs for better parsing
- Log context includes trace and span IDs
- Logs collected by Promtail and sent to Loki

## Health Checks

Both services include health endpoints:
- Library Service: `GET /health`
- WebUI Service: `GET /health`

Kubernetes readiness and liveness probes are configured automatically.

## Testing

After deployment, test the services:

```bash
# Test Library Service health
curl http://library.local/health

# Test book search
curl "http://library.local/api/search?q=python"

# Test WebUI
curl http://webui.local/health
```

## Upgrading

```bash
# Upgrade the deployment
helm upgrade reference-apps . \
  --set libraryService.image.tag=v2.0.0 \
  --set webuiService.image.tag=v2.0.0
```

## Uninstallation

```bash
helm uninstall reference-apps
```

## Troubleshooting

### Common Issues

**Pods not starting:**
```bash
kubectl get pods
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

**Image pull errors:**
- Verify image repository and tag are correct
- Check image pull secrets if using private registry
- Ensure images exist in the specified registry

**Service communication issues:**
- Verify service names and ports in environment variables
- Check network policies if enabled
- Ensure observability stack endpoints are accessible

**Missing telemetry data:**
- Verify observability stack is running: `kubectl get pods -n observability`
- Check service annotations for Prometheus scraping
- Verify OpenTelemetry endpoint configuration

### Debugging Commands

```bash
# Check service status
kubectl get svc

# View ingress configuration  
kubectl get ingress

# Check service endpoints
kubectl get endpoints

# View service logs
kubectl logs -l app.kubernetes.io/component=library-service
kubectl logs -l app.kubernetes.io/component=webui-service
```