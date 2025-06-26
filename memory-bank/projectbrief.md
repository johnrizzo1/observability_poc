# Observability Stack Helm Chart Conversion

## Project Overview
Converting a Docker Compose-based observability stack to Kubernetes using Helm charts. The project includes two application services (library-service and webui-service) with a comprehensive observability stack.

## Core Requirements
- Convert docker-compose.yml observability stack to Kubernetes Helm chart
- Maintain functionality parity between Docker Compose and Kubernetes deployments
- Support for metrics, logs, traces, and profiling collection
- Ensure proper service discovery and configuration management

## Components to Convert
### Application Services
- library-service (Python, port 8000)
- webui-service (Node.js, port 3001)

### Observability Stack
- Prometheus (metrics collection)
- Loki (log aggregation)
- Tempo (distributed tracing)
- Mimir (long-term metrics storage)
- Pyroscope (continuous profiling)
- Grafana (visualization)
- Alloy (profiling collection agent)
- Promtail (log collection agent)

## Success Criteria
- All observability components deployed and functional in Kubernetes
- Service discovery working between components
- Configuration files properly mounted as ConfigMaps
- RBAC permissions configured for service discovery
- Ingress access configured for web interfaces