# Reading Library Observability Reference Application

A multi-service application demonstrating comprehensive observability with the Grafana stack (Prometheus, Loki, Tempo, Mimir, Grafana, and Pyroscope).

## Architecture

- **WebUI Service**: React frontend with Node.js backend (Port 3000)
- **Library Service**: Python FastAPI service that integrates with OpenLibrary API (Port 8000)
- **Observability Stack**: Full Grafana stack for metrics, logs, traces, and profiling

## Services

### WebUI Service

- **Frontend**: React 19.1.0 with TypeScript
- **Backend**: Node.js with Express 4.21.2
- **Features**: Book search UI, API proxy to Library Service
- **Instrumentation**: OpenTelemetry tracing, Prometheus metrics, structured logging

### Library Service

- **Framework**: Python 3.11 with FastAPI 0.104.1
- **API Integration**: OpenLibrary.org for book data
- **Endpoints**: Health check, book search, book details
- **Instrumentation**: OpenTelemetry, Prometheus metrics, Pyroscope profiling

## Observability Features

- **Metrics**: Prometheus & Mimir for request rates, latencies, error rates
- **Logs**: Loki for centralized logging with structured JSON logs
- **Traces**: Tempo for distributed tracing across services
- **Profiles**: Pyroscope for continuous profiling of both services
- **Visualization**: Grafana dashboards for all telemetry data
- **Collection**: Promtail for logs, Alloy for profiles

## Prerequisites

- Docker & Docker Compose (for local development)
- Kubernetes cluster (for K8s deployment)
- Helm 3.0+ (for K8s deployment)
- Make (for build commands)

## Quick Start

### Option 1: Local Development with Docker Compose

1. **Build and start all services:**

```bash
make build
make deploy-local
```

2. **Access the services:**

- WebUI: <http://localhost:3001>
- Library API: <http://localhost:8000>
- Grafana: <http://localhost:3000> (admin/admin)
- Prometheus: <http://localhost:9091>
- Pyroscope: <http://localhost:4040>

3. **Test the application:**

```bash
make test-search
```

4. **View logs:**

```bash
make logs-local
```

5. **Stop services:**

```bash
make stop-local
make clean
```

### Option 2: Kubernetes Deployment with Helm

#### Step 1: Deploy Observability Stack

1. **Add Helm repositories:**

```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add traefik https://traefik.github.io/charts
helm repo update
```

2. **Install Traefik ingress controller:**

```bash
helm install traefik traefik/traefik \
  --namespace traefik-system \
  --create-namespace \
  --set "service.type=LoadBalancer"
```

3. **Deploy observability stack:**

```bash
cd infrastructure/k8s/observability-stack
helm dependency update
helm install observability-stack . \
  --namespace observability \
  --create-namespace
```

4. **Configure access for local clusters:**

For **kind** clusters (Kubernetes in Docker), set up port forwarding:

```bash
# Port forward Traefik (run in background)
kubectl port-forward -n traefik-system svc/traefik 8080:80 8443:443 &
```

Add to `/etc/hosts`:

```
127.0.0.1 grafana.local prometheus.local loki.local tempo.local mimir.local pyroscope.local
```

**Access URLs:**

- Grafana: <http://grafana.local:8080> (admin/admin)
- Prometheus: <http://prometheus.local:8080>
- Pyroscope: <http://pyroscope.local:8080>
- Mimir: <http://mimir.local:8080>

For **cloud clusters** with LoadBalancer support, get the external IP:

```bash
kubectl get svc -n traefik-system traefik
# Use the EXTERNAL-IP with standard ports 80/443
```

#### Step 2: Deploy Reference Applications

1. **Build and push Docker images:**

```bash
# Build images
make build

# Tag and push to your registry (replace with your registry)
docker tag observability_poc-library-service:latest your-registry/library-service:latest
docker tag observability_poc-webui-service:latest your-registry/webui-service:latest
# docker push your-registry/library-service:latest
# docker push your-registry/webui-service:latest
```

2. **Deploy applications:**

```bash
cd infrastructure/k8s/reference-apps
helm install reference-apps . --namespace reference-apps --create-namespace \
  --set libraryService.image.repository=your-registry/library-service \
  --set webuiService.image.repository=your-registry/webui-service
```

3. **Configure local access:**

For **kind** clusters, add to `/etc/hosts`:

```
127.0.0.1 library.local webui.local
```

**Access URLs:**

- WebUI: <http://webui.local:8080>
- Library API: <http://library.local:8080>

## Makefile Commands

- `make build` - Build Docker images for all services
- `make deploy-local` - Deploy with docker-compose
- `make deploy-k8s` - Deploy to Kubernetes (requires configured kubectl)
- `make test-search` - Test the search API endpoint
- `make logs-local` - View logs from all services
- `make stop-local` - Stop docker-compose services
- `make clean` - Clean up containers and volumes

## Development

### Running Services Locally (without Docker)

**Library Service:**

```bash
cd services/library
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**WebUI Service:**

```bash
cd services/webui
npm install
npm start

# In another terminal, start React dev server:
cd services/webui/client
npm install
npm start
```

### Adding New Features

1. **New API Endpoints**: Add to `services/library/main.py`
2. **UI Components**: Add to `services/webui/client/src/`
3. **Instrumentation**: OpenTelemetry auto-instruments most operations

## Monitoring & Debugging

### Grafana Dashboards

1. Access Grafana at <http://localhost:3000> (Docker Compose) or <http://grafana.local:8080> (K8s)
2. Default credentials: admin/admin
3. Pre-configured datasources for all observability tools
4. Explore data using the Explore tab

### Viewing Traces

1. Navigate to Grafana → Explore → Tempo
2. Search by trace ID (found in logs) or service name
3. Click traces to see the full request flow

### Analyzing Profiles

1. Access Pyroscope at <http://localhost:4040> (local) or via Grafana
2. Select service and time range
3. View flame graphs for CPU and memory usage

### Troubleshooting

**Services not starting:**

- Check logs: `docker-compose logs [service-name]`
- Verify ports are not in use: `lsof -i :3000`

**No metrics/logs/traces:**

- Verify observability stack is running: `docker-compose ps`
- Check service health endpoints: `/health`
- Ensure services can reach observability endpoints

**Kubernetes issues:**

- Check pod status: `kubectl get pods -n observability`
- View pod logs: `kubectl logs -n observability [pod-name]`
- Verify Traefik is running: `kubectl get pods -n traefik-system`
- Check ingress resources: `kubectl get ingress -n observability`
- For kind clusters, ensure port forwarding is active: `kubectl port-forward -n traefik-system svc/traefik 8080:80 &`

## Architecture Decisions

- **OpenTelemetry**: Industry standard for observability instrumentation
- **Structured Logging**: JSON format for better parsing and searching
- **Service Mesh Ready**: Services communicate via DNS names
- **12-Factor App**: Configuration via environment variables
- **Graceful Shutdown**: Proper signal handling for container orchestration
