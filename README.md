# Reading Library Observability Reference Application

A multi-service application demonstrating observability with the Grafana stack (Prometheus, Loki, Tempo, Mimir, Grafana, and Pyroscope).

## Architecture

- **WebUI Service**: React frontend with Node.js backend
- **Library Service**: Python FastAPI service that integrates with OpenLibrary API
- **Observability Stack**: Full Grafana stack for metrics, logs, traces, and profiling

## Services

### WebUI (Port 3000)
- React frontend for browsing and searching books
- Node.js backend with Express
- Instrumented with OpenTelemetry

### Library Service (Port 8000)
- Python FastAPI backend
- Integrates with OpenLibrary API
- Provides book search and metadata

## Observability Features

- **Metrics**: Prometheus & Mimir for request rates, latencies, error rates
- **Logs**: Loki for centralized logging with structured logs
- **Traces**: Tempo for distributed tracing across services
- **Profiles**: Pyroscope for continuous profiling
- **Visualization**: Grafana dashboards for all telemetry data

## Quick Start

### Local Development
```bash
docker-compose up
```

### Kubernetes Deployment
```bash
helm install reading-library ./helm/charts/reading-library
```