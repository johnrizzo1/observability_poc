# Testing Observability Features

## Generating Test Traffic

### Search for Books
```bash
# Single search
curl "http://localhost:3000/api/search?q=python&limit=10"

# Generate continuous traffic
while true; do
  QUERIES=("python" "javascript" "kubernetes" "docker" "golang" "rust" "machine learning")
  QUERY=${QUERIES[$RANDOM % ${#QUERIES[@]}]}
  curl -s "http://localhost:3000/api/search?q=$QUERY&limit=5" > /dev/null
  echo "Searched for: $QUERY"
  sleep 2
done
```

### Create Error Scenarios
```bash
# Invalid search (empty query)
curl "http://localhost:3000/api/search?q=&limit=10"

# Request non-existent book
curl "http://localhost:3000/api/book/invalid-book-id"
```

## Viewing Observability Data

### 1. Metrics in Prometheus
Navigate to http://localhost:9090 and try these queries:

```promql
# Request rate
sum(rate(webui_http_requests_total[5m])) by (method)

# Response time percentiles
histogram_quantile(0.95, sum(rate(webui_http_request_duration_seconds_bucket[5m])) by (le))

# Library service requests
sum(rate(library_requests_total[5m])) by (endpoint)

# OpenLibrary API calls
sum(rate(openlibrary_requests_total[5m])) by (status)
```

### 2. Distributed Tracing in Grafana
1. Open Grafana: http://localhost:3001 (admin/admin)
2. Go to Explore → Select Tempo datasource
3. Search for traces by:
   - Service name: `webui-service` or `library-service`
   - Trace ID (from logs)
   - Duration filters

### 3. Logs in Loki
In Grafana Explore with Loki datasource:

```logql
# All logs from library service
{job="docker"} |= "library-service"

# Error logs
{job="docker"} |= "error"

# Logs with trace correlation
{job="docker"} |= "trace_id"

# Search-specific logs
{job="docker"} |= "Searching for books"
```

### 4. Cross-Signal Correlation
1. Find a trace ID in the logs
2. Search for the trace in Tempo
3. View the full request flow across services
4. Check metrics for the same time period

## Example Observability Scenarios

### Scenario 1: Slow Request Investigation
1. Generate traffic and look for slow requests in metrics
2. Find trace IDs for slow requests in logs
3. Analyze the trace to identify bottlenecks
4. Check if it's the OpenLibrary API or internal processing

### Scenario 2: Error Rate Analysis
1. Monitor error rates in Prometheus
2. Correlate with specific log entries
3. Use traces to understand error propagation
4. Create alerts for error thresholds

### Scenario 3: Service Dependencies
1. View service maps in Tempo
2. Analyze call patterns between services
3. Identify potential optimization opportunities

## Creating Custom Dashboards

### Book Search Performance Dashboard
Create a new dashboard in Grafana with:
- Search request rate
- Search latency histogram
- Top searched terms (requires log parsing)
- OpenLibrary API performance
- Error rate by endpoint

### Service Health Dashboard
- Service uptime
- Resource usage (CPU, memory)
- Request success rate
- Active connections
- Response time trends