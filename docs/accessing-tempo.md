# Accessing Tempo in the Observability Stack

Tempo is a distributed tracing backend that stores and queries traces. Like Loki, it doesn't have a built-in web UI and is primarily accessed through Grafana or its API.

## Access Methods

### 1. Via Grafana (Recommended)
The primary way to interact with Tempo is through Grafana:
- Access Grafana at: http://grafana.local:8080
- Navigate to "Explore" in the left sidebar
- Select "Tempo" as the datasource
- Search traces by:
  - Trace ID
  - Service name
  - Span attributes
  - Duration

### 2. Via REST API
Tempo exposes several APIs for programmatic access:

```bash
# With port forwarding active (kubectl port-forward -n observability svc/observability-stack-tempo 3200:3100)

# Query trace by ID
curl http://localhost:3200/api/traces/{traceID}

# Search traces
curl -G -s "http://localhost:3200/api/search" \
  --data-urlencode 'service.name=webui-service' \
  --data-urlencode 'start=1609459200' \
  --data-urlencode 'end=1609545600'

# Get service names
curl http://localhost:3200/api/v2/search/tag/service.name/values

# Get trace metrics
curl http://localhost:3200/api/v2/search/tag/.service/values
```

### 3. Via Tempo CLI
Tempo provides a CLI tool for querying:

```bash
# Download tempo-cli from: https://github.com/grafana/tempo/releases

# Query trace by ID
tempo-cli query api search --use-grpc "{.service.name=\"webui-service\"}"

# Get trace by ID
tempo-cli query trace-id <trace-id>
```

## Common API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/ready` | Health check endpoint |
| `/metrics` | Prometheus metrics |
| `/api/traces/{traceID}` | Get trace by ID |
| `/api/search` | Search traces |
| `/api/search/tags` | Get available tags |
| `/api/v2/search/tag/{tag}/values` | Get values for a specific tag |
| `/api/echo` | Test endpoint |

## Trace Ingestion Endpoints

Tempo accepts traces in multiple formats:

| Protocol | Port | Endpoint | Description |
|----------|------|----------|-------------|
| Jaeger Thrift Compact | 6831/UDP | - | Jaeger agent compact thrift protocol |
| Jaeger Thrift Binary | 6832/UDP | - | Jaeger agent binary thrift protocol |
| Jaeger Thrift HTTP | 14268/TCP | `/api/traces` | Jaeger collector HTTP |
| Jaeger gRPC | 14250/TCP | - | Jaeger collector gRPC |
| Zipkin | 9411/TCP | `/api/v1/spans`, `/api/v2/spans` | Zipkin JSON/Proto |
| OTLP gRPC | 4317/TCP | - | OpenTelemetry gRPC |
| OTLP HTTP | 4318/TCP | `/v1/traces` | OpenTelemetry HTTP |
| OpenCensus | 55678/TCP | - | OpenCensus protocol |

## Example Queries in Grafana

### Search by Service
1. Go to Explore → Tempo
2. Query type: "Search"
3. Service Name: Select from dropdown or type service name
4. Add additional filters as needed

### Search by Trace ID
1. Go to Explore → Tempo
2. Query type: "TraceQL"
3. Enter trace ID in the search box

### TraceQL Examples
```traceql
# Find traces from a specific service
{.service.name="webui-service"}

# Find traces with errors
{status.code=2}

# Find slow traces (> 1s)
{duration > 1s}

# Combine conditions
{.service.name="webui-service" && duration > 500ms && status.code=2}

# Find traces with specific HTTP status
{span.http.status_code=500}
```

## Integration with Other Tools

### Logs to Traces Correlation
In Grafana, when viewing logs from Loki:
1. Look for trace_id field in log entries
2. Click on the trace ID to jump directly to the trace in Tempo

### Metrics to Traces Correlation
When viewing metrics in Prometheus/Grafana:
1. Look for exemplars (if enabled)
2. Click on exemplar points to see associated traces

## Troubleshooting

### No Traces Appearing
1. Verify services are instrumented with OpenTelemetry
2. Check OTEL_EXPORTER_OTLP_ENDPOINT environment variable
3. Ensure Tempo is receiving traces: `curl http://tempo.local:8080/metrics | grep tempo_ingester_traces_created_total`

### Trace Not Found
- Traces may take a few seconds to be queryable
- Default retention is 48 hours
- Check if trace was sampled (sampling rate configuration)

## Architecture Notes

In our deployment:
- Tempo runs as a single binary for simplicity
- Traces are stored locally (not recommended for production)
- Supports multiple trace formats (Jaeger, Zipkin, OTLP)
- Integrated with Grafana for visualization
- Traces are linked with logs via trace_id field