# Deployment Guide

## Local Development with Docker Compose

### Prerequisites
- Docker and Docker Compose installed
- At least 8GB of available RAM
- Ports 3000, 3001, 8000, 9090 available

### Quick Start
```bash
# Build and start all services
make deploy-local

# View logs
make logs-local

# Check service status
make status-local
```

### Accessing Services
- **WebUI**: http://localhost:3000
- **Library API**: http://localhost:8000
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Loki**: http://localhost:3100
- **Tempo**: http://localhost:3200

## Kubernetes Deployment with Helm

### Prerequisites
- Kubernetes cluster (1.20+)
- Helm 3.x installed
- kubectl configured
- Container registry access

### Building and Pushing Images
```bash
# Build images
make build

# Tag and push to your registry
docker tag reading-library/library:latest your-registry/reading-library/library:latest
docker tag reading-library/webui:latest your-registry/reading-library/webui:latest

docker push your-registry/reading-library/library:latest
docker push your-registry/reading-library/webui:latest
```

### Update Helm Values
Edit `helm/charts/reading-library/values.yaml`:
```yaml
webui:
  image:
    repository: your-registry/reading-library/webui

library:
  image:
    repository: your-registry/reading-library/library
```

### Deploy to Kubernetes
```bash
# Install/upgrade the application
make deploy-k8s

# Check deployment status
kubectl get pods
kubectl get services
kubectl get ingress
```

### Configure Ingress
Update the ingress host in values.yaml:
```yaml
webui:
  ingress:
    hosts:
      - host: your-domain.com
```

## Observability Features

### Metrics
- Request rates and latencies
- Error rates
- Service-specific metrics
- OpenLibrary API call metrics

### Distributed Tracing
- Cross-service request tracing
- Latency breakdown
- Service dependency mapping

### Logging
- Structured JSON logging
- Centralized log aggregation
- Correlation with traces via trace IDs

### Dashboards
Pre-configured Grafana dashboards include:
- Service overview
- Request rates and latencies
- Error tracking
- API performance

## Troubleshooting

### Common Issues

1. **Services not starting**
   ```bash
   docker-compose logs [service-name]
   kubectl logs -l app=[service-name]
   ```

2. **Cannot access WebUI**
   - Check if all services are healthy
   - Verify ingress configuration
   - Check service connectivity

3. **No metrics showing**
   - Verify Prometheus targets: http://localhost:9090/targets
   - Check service metrics endpoints
   - Ensure services are instrumented correctly

4. **Traces not appearing**
   - Check Tempo is receiving data
   - Verify OTLP endpoint configuration
   - Look for errors in service logs