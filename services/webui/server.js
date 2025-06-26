// Initialize Pyroscope profiling first
const Pyroscope = require('@pyroscope/nodejs');

Pyroscope.init({
  serverAddress: process.env.PYROSCOPE_SERVER_ADDRESS || 'http://observability-stack-pyroscope.observability.svc.cluster.local:4040',
  appName: 'webui-service',
  tags: {
    service: 'webui-service',
    environment: 'development'
  }
});

const express = require('express');
const cors = require('cors');
const axios = require('axios');
const winston = require('winston');
const path = require('path');
const client = require('prom-client');

// OpenTelemetry setup
const { NodeSDK } = require('@opentelemetry/sdk-node');
const { getNodeAutoInstrumentations } = require('@opentelemetry/auto-instrumentations-node');
const { Resource } = require('@opentelemetry/resources');
const { SemanticResourceAttributes } = require('@opentelemetry/semantic-conventions');
const { OTLPTraceExporter } = require('@opentelemetry/exporter-trace-otlp-grpc');
const { OTLPMetricExporter } = require('@opentelemetry/exporter-metrics-otlp-grpc');
const opentelemetry = require('@opentelemetry/api');

// Configure structured logging
const LokiTransport = require('./loki-transport');

const logger = winston.createLogger({
  level: 'info',
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.json()
  ),
  defaultMeta: { service: 'webui' },
  transports: [
    new winston.transports.Console(),
    new LokiTransport({
      lokiUrl: process.env.LOKI_URL || 'http://loki:3100/loki/api/v1/push',
      serviceName: 'webui'
    })
  ]
});

// Initialize OpenTelemetry
const sdk = new NodeSDK({
  resource: new Resource({
    [SemanticResourceAttributes.SERVICE_NAME]: 'webui-service',
  }),
  traceExporter: new OTLPTraceExporter({
    url: process.env.OTEL_EXPORTER_OTLP_ENDPOINT || 'http://tempo:4317',
  }),
  instrumentations: [
    getNodeAutoInstrumentations({
      '@opentelemetry/instrumentation-fs': {
        enabled: false,
      },
    }),
  ],
});

sdk.start();

const tracer = opentelemetry.trace.getTracer('webui-service');

// Prometheus metrics
const register = new client.Registry();
client.collectDefaultMetrics({ register });

const httpRequestDuration = new client.Histogram({
  name: 'webui_http_request_duration_seconds',
  help: 'Duration of HTTP requests in seconds',
  labelNames: ['method', 'route', 'status_code'],
  registers: [register]
});

const httpRequestTotal = new client.Counter({
  name: 'webui_http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'route', 'status_code'],
  registers: [register]
});

const libraryApiCalls = new client.Counter({
  name: 'webui_library_api_calls_total',
  help: 'Total number of calls to library service',
  labelNames: ['endpoint', 'status'],
  registers: [register]
});

const app = express();
const PORT = process.env.PORT || 3000;
const LIBRARY_SERVICE_URL = process.env.LIBRARY_SERVICE_URL || 'http://library-service:8000';

app.use(cors());
app.use(express.json());

// Metrics middleware
app.use((req, res, next) => {
  const start = Date.now();
  
  res.on('finish', () => {
    const duration = (Date.now() - start) / 1000;
    httpRequestDuration.labels(req.method, req.route?.path || req.path, res.statusCode).observe(duration);
    httpRequestTotal.labels(req.method, req.route?.path || req.path, res.statusCode).inc();
  });
  
  next();
});

// Request logging middleware
app.use((req, res, next) => {
  const span = tracer.startSpan(`${req.method} ${req.path}`);
  req.span = span;
  
  logger.info('Incoming request', {
    method: req.method,
    path: req.path,
    headers: req.headers,
    spanId: span.spanContext().spanId,
    traceId: span.spanContext().traceId
  });
  
  res.on('finish', () => {
    span.setStatus({ code: res.statusCode < 400 ? 1 : 2 });
    span.end();
    
    logger.info('Request completed', {
      method: req.method,
      path: req.path,
      statusCode: res.statusCode,
      spanId: span.spanContext().spanId,
      traceId: span.spanContext().traceId
    });
  });
  
  next();
});

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'webui' });
});

// Metrics endpoint
app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});

// Proxy search requests to library service
app.get('/api/search', async (req, res) => {
  const span = req.span || tracer.startSpan('search_books');
  const { q, limit = 10 } = req.query;
  
  try {
    span.setAttributes({
      'search.query': q,
      'search.limit': limit
    });
    
    logger.info('Searching for books', { query: q, limit });
    
    const response = await axios.get(`${LIBRARY_SERVICE_URL}/api/search`, {
      params: { q, limit },
      headers: {
        'traceparent': `00-${span.spanContext().traceId}-${span.spanContext().spanId}-01`
      }
    });
    
    libraryApiCalls.labels('search', response.status).inc();
    
    res.json(response.data);
  } catch (error) {
    logger.error('Library service error', {
      error: error.message,
      query: q,
      spanId: span.spanContext().spanId,
      traceId: span.spanContext().traceId
    });
    
    libraryApiCalls.labels('search', error.response?.status || 'error').inc();
    
    res.status(error.response?.status || 500).json({
      error: 'Failed to search books',
      message: error.message
    });
  } finally {
    span.end();
  }
});

// Proxy book details requests to library service
app.get('/api/book/:bookId', async (req, res) => {
  const span = req.span || tracer.startSpan('get_book');
  const { bookId } = req.params;
  
  try {
    span.setAttribute('book.id', bookId);
    
    logger.info('Fetching book details', { bookId });
    
    const response = await axios.get(`${LIBRARY_SERVICE_URL}/api/book/${bookId}`, {
      headers: {
        'traceparent': `00-${span.spanContext().traceId}-${span.spanContext().spanId}-01`
      }
    });
    
    libraryApiCalls.labels('book_details', response.status).inc();
    
    res.json(response.data);
  } catch (error) {
    logger.error('Library service error', {
      error: error.message,
      bookId,
      spanId: span.spanContext().spanId,
      traceId: span.spanContext().traceId
    });
    
    libraryApiCalls.labels('book_details', error.response?.status || 'error').inc();
    
    res.status(error.response?.status || 500).json({
      error: 'Failed to fetch book details',
      message: error.message
    });
  } finally {
    span.end();
  }
});

// Serve React app in production
if (process.env.NODE_ENV === 'production') {
  app.use(express.static(path.join(__dirname, 'client/build')));
  
  app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, 'client/build', 'index.html'));
  });
}

app.listen(PORT, () => {
  logger.info(`WebUI service listening on port ${PORT}`);
});

// Graceful shutdown
process.on('SIGTERM', async () => {
  logger.info('SIGTERM received, shutting down gracefully');
  await sdk.shutdown();
  process.exit(0);
});