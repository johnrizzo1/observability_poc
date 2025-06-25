# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview
This is an observability proof-of-concept (POC) project demonstrating comprehensive monitoring and observability for a microservices application. It includes a React frontend, Node.js/Express middleware, and Python FastAPI backend, all integrated with a full Grafana observability stack.

## Technology Stack
- **Frontend**: React 19.1.0 with TypeScript
- **Backend Services**:
  - WebUI Service: Node.js with Express 4.21.2
  - Library Service: Python 3.11 with FastAPI 0.104.1
- **Observability Stack**:
  - Grafana 11.0.0 (visualization)
  - Prometheus (metrics)
  - Loki (logs)
  - Tempo (distributed tracing)
  - Mimir (long-term metrics storage)
  - Pyroscope (continuous profiling)
- **Infrastructure**: Docker Compose (local), Kubernetes with Helm charts

## Project Structure
```
observability_poc/
├── services/
│   ├── library/         # Python FastAPI service
│   │   ├── main.py     # Main application entry
│   │   └── requirements.txt
│   └── webui/          # Node.js/React service
│       ├── server.js   # Express server
│       ├── client/     # React frontend
│       │   └── src/
│       │       └── index.tsx
│       └── package.json
├── infrastructure/
│   ├── docker/         # Docker configurations
│   └── k8s/           # Kubernetes manifests and Helm charts
├── observability/      # Grafana stack configurations
└── Makefile           # Build and deployment commands
```

## Essential Commands

### Build and Deployment
```bash
# Build Docker images
make build

# Deploy locally with docker-compose
make deploy-local

# Deploy to Kubernetes
make deploy-k8s

# View local logs
make logs-local

# Stop local deployment
make stop-local

# Clean up
make clean
```

### Testing
```bash
# Test the search API endpoint
make test-search

# Run Python tests (from library service directory)
cd services/library && python -m pytest

# Run React tests (from webui client directory)
cd services/webui/client && npm test
```

### Development
```bash
# Install Python dependencies
cd services/library && pip install -r requirements.txt

# Install Node.js dependencies
cd services/webui && npm install
cd services/webui/client && npm install

# Run services locally (without Docker)
# Library service:
cd services/library && uvicorn main:app --reload --port 8000

# WebUI service:
cd services/webui && npm start

# React development server:
cd services/webui/client && npm start
```

## Service Architecture

### WebUI Service (Port 3000)
- **Server**: Express.js server at `/services/webui/server.js`
- **Client**: React app served from `/services/webui/client/build`
- **API Proxy**: Forwards `/api/*` requests to Library Service
- **Instrumentation**: OpenTelemetry for tracing, Prometheus metrics, Winston logging

### Library Service (Port 8000)
- **Main App**: FastAPI application at `/services/library/main.py`
- **Endpoints**:
  - `GET /health` - Health check
  - `GET /api/search?query={query}` - Search books
  - `POST /api/search` - Search with JSON body
- **Instrumentation**: OpenTelemetry, Prometheus metrics via prometheus-fastapi-instrumentator

### Observability Stack
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Tempo**: http://localhost:3200 (traces)
- **Loki**: http://localhost:3100 (logs)
- **Pyroscope**: http://localhost:4040 (profiling)

## Key Configuration Files
- `docker-compose.yaml` - Local development stack
- `infrastructure/k8s/observability-poc/values.yaml` - Helm chart configuration
- `observability/grafana/provisioning/` - Grafana dashboards and datasources
- `observability/prometheus/prometheus.yaml` - Metrics collection config

## Observability Features
1. **Distributed Tracing**: Traces flow from React → Express → FastAPI using OpenTelemetry
2. **Metrics**: Application and system metrics collected by Prometheus
3. **Logging**: Structured JSON logs aggregated by Loki
4. **Profiling**: Continuous profiling with Pyroscope for performance analysis
5. **Dashboards**: Pre-configured Grafana dashboards for all telemetry data

## Development Guidelines
- All services use OpenTelemetry for instrumentation
- Trace context propagation is automatic between services
- Logs should be structured JSON format
- Metrics follow Prometheus naming conventions
- Environment variables control observability endpoints

## Common Tasks

### Adding New Endpoints
1. Add endpoint to FastAPI app in `services/library/main.py`
2. Update proxy routes in `services/webui/server.js` if needed
3. Instrumentation is automatic via decorators/middleware

### Viewing Traces
1. Access Grafana at http://localhost:3001
2. Navigate to Explore → Tempo datasource
3. Search by trace ID or service name

### Debugging Issues
- Check service health: `curl http://localhost:3000/health` and `curl http://localhost:8000/health`
- View logs: `make logs-local` or check Loki in Grafana
- Check metrics: Prometheus UI or Grafana dashboards
- Trace requests: Look for trace IDs in logs, search in Tempo

## Environment Variables
Key environment variables used across services:
- `OTEL_EXPORTER_OTLP_ENDPOINT` - OpenTelemetry collector endpoint
- `OTEL_SERVICE_NAME` - Service identifier for telemetry
- `METRICS_PORT` - Prometheus metrics endpoint port
- `LOG_LEVEL` - Logging verbosity (default: info)