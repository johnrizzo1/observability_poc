# Accessing Loki in the Observability Stack

Loki is a log aggregation system that doesn't have a built-in web UI. Here's how to interact with it:

## Access Methods

### 1. Via Grafana (Recommended)
The primary way to interact with Loki is through Grafana:
- Access Grafana at: http://grafana.local:8080
- Navigate to "Explore" in the left sidebar
- Select "Loki" as the datasource
- Use LogQL queries to search logs

### 2. Via REST API
Loki exposes a REST API for programmatic access. With port forwarding active:

```bash
# Check if Loki is healthy
curl http://loki.local:8080/ready

# Get available labels
curl http://loki.local:8080/loki/api/v1/labels

# Query logs (example)
curl -G -s "http://loki.local:8080/loki/api/v1/query_range" \
  --data-urlencode 'query={app="webui-service"}' \
  --data-urlencode 'start=1609459200' \
  --data-urlencode 'end=1609545600'
```

### 3. Via LogCLI
LogCLI is Loki's command-line client:

```bash
# Install LogCLI
brew install logcli  # macOS
# or download from: https://github.com/grafana/loki/releases

# Set Loki address
export LOKI_ADDR=http://loki.local:8080

# Query logs
logcli query '{app="webui-service"}'

# Stream logs in real-time
logcli query '{app="webui-service"}' --tail
```

## Common API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/ready` | Health check endpoint |
| `/metrics` | Prometheus metrics |
| `/config` | Current Loki configuration |
| `/loki/api/v1/labels` | Get all label names |
| `/loki/api/v1/label/<name>/values` | Get label values |
| `/loki/api/v1/query` | Query logs at a single point in time |
| `/loki/api/v1/query_range` | Query logs over a range of time |
| `/loki/api/v1/tail` | Stream logs in real-time |

## Troubleshooting

### "Too many unhealthy instances in the ring" Error
This error occurs when Loki is configured for distributed mode but doesn't have enough instances. This is normal in a single-node deployment and doesn't affect log ingestion or basic queries.

### No Web UI
Unlike Prometheus or Grafana, Loki doesn't have a built-in web UI. Use Grafana's Explore feature for a visual interface to query logs.

## Example LogQL Queries in Grafana

```logql
# Show all logs from webui-service
{app="webui-service"}

# Filter for errors
{app="webui-service"} |= "error"

# Parse JSON logs and filter
{app="webui-service"} | json | level="error"

# Count logs per service
sum by (app) (rate({app=~".+"} [5m]))
```

## Architecture Notes

In our deployment:
- Loki runs in SingleBinary mode (all components in one process)
- Logs are stored locally on the pod (not recommended for production)
- Promtail agents forward logs from all pods to Loki
- Grafana connects to Loki for visualization