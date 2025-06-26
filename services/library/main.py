import os
import time
import logging
import httpx
from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pythonjsonlogger import jsonlogger
from prometheus_client import Counter, Histogram, generate_latest
from fastapi.responses import PlainTextResponse
import pyroscope

# Configure Pyroscope profiling
pyroscope.configure(
    application_name="library-service",
    server_address=os.getenv("PYROSCOPE_SERVER", "http://observability-stack-pyroscope.observability.svc.cluster.local:4040"),
    tags={
        "service": "library-service",
        "environment": os.getenv("NODE_ENV", "development")
    }
)

# Configure structured logging
import sys
from loki_handler import LokiHandler

# Console handler for stdout
console_handler = logging.StreamHandler(sys.stdout)
formatter = jsonlogger.JsonFormatter()
console_handler.setFormatter(formatter)

# Loki handler for direct log shipping
loki_handler = LokiHandler(loki_url=os.getenv("LOKI_URL", "http://loki:3100/loki/api/v1/push"), service_name="library")

logger = logging.getLogger()
logger.setLevel(logging.INFO)
logger.handlers = []  # Clear any existing handlers
logger.addHandler(console_handler)
logger.addHandler(loki_handler)

# Metrics
request_count = Counter('library_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
request_duration = Histogram('library_request_duration_seconds', 'Request duration', ['method', 'endpoint'])
openlibrary_requests = Counter('openlibrary_requests_total', 'OpenLibrary API requests', ['endpoint', 'status'])

# Models
class Book(BaseModel):
    key: str
    title: str
    author_name: Optional[List[str]] = []
    first_publish_year: Optional[int] = None
    cover_i: Optional[int] = None
    isbn: Optional[List[str]] = []
    
    @property
    def cover_url(self) -> Optional[str]:
        if self.cover_i:
            return f"https://covers.openlibrary.org/b/id/{self.cover_i}-L.jpg"
        return None

class SearchResponse(BaseModel):
    results: List[Book]
    total: int

# OpenTelemetry setup
from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

# Configure OpenTelemetry
resource = Resource(attributes={
    SERVICE_NAME: "library-service"
})

# Tracing
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)

otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://tempo:4317")
span_exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(span_exporter))

# Metrics
metrics.set_meter_provider(MeterProvider(resource=resource))
meter = metrics.get_meter(__name__)

# Pyroscope profiling
pyroscope.configure(
    application_name="library-service",
    server_address=os.getenv("PYROSCOPE_SERVER", "http://pyroscope:4040"),
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Library service starting up", extra={"service": "library", "event": "startup"})
    yield
    # Shutdown
    logger.info("Library service shutting down", extra={"service": "library", "event": "shutdown"})

app = FastAPI(title="Library Service", lifespan=lifespan)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instrument FastAPI and HTTPX
FastAPIInstrumentor.instrument_app(app)
HTTPXClientInstrumentor().instrument()

@app.middleware("http")
async def add_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    request_count.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "library"}

@app.get("/metrics")
async def metrics():
    return PlainTextResponse(generate_latest())

@app.get("/api/search", response_model=SearchResponse)
async def search_books(q: str, limit: int = 10):
    with tracer.start_as_current_span("search_books") as span:
        span.set_attribute("search.query", q)
        span.set_attribute("search.limit", limit)
        
        logger.info("Searching for books", extra={
            "query": q,
            "limit": limit,
            "span_id": span.get_span_context().span_id,
            "trace_id": span.get_span_context().trace_id
        })
        
        try:
            async with httpx.AsyncClient() as client:
                with tracer.start_as_current_span("openlibrary_api_call"):
                    response = await client.get(
                        "https://openlibrary.org/search.json",
                        params={"q": q, "limit": limit},
                        timeout=10.0
                    )
                    
                    openlibrary_requests.labels(
                        endpoint="search",
                        status=response.status_code
                    ).inc()
                    
                    if response.status_code != 200:
                        logger.error("OpenLibrary API error", extra={
                            "status_code": response.status_code,
                            "query": q
                        })
                        raise HTTPException(status_code=502, detail="OpenLibrary API error")
                    
                    data = response.json()
                    
                    books = []
                    for doc in data.get("docs", [])[:limit]:
                        book = Book(
                            key=doc.get("key", ""),
                            title=doc.get("title", "Unknown"),
                            author_name=doc.get("author_name", []),
                            first_publish_year=doc.get("first_publish_year"),
                            cover_i=doc.get("cover_i"),
                            isbn=doc.get("isbn", [])
                        )
                        books.append(book)
                    
                    logger.info("Search completed", extra={
                        "query": q,
                        "results_count": len(books),
                        "total_found": data.get("numFound", 0)
                    })
                    
                    return SearchResponse(
                        results=books,
                        total=data.get("numFound", 0)
                    )
                    
        except httpx.TimeoutException:
            logger.error("OpenLibrary API timeout", extra={"query": q})
            raise HTTPException(status_code=504, detail="OpenLibrary API timeout")
        except Exception as e:
            logger.error("Search error", extra={"query": q, "error": str(e)})
            raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/book/{book_id}")
async def get_book(book_id: str):
    with tracer.start_as_current_span("get_book") as span:
        span.set_attribute("book.id", book_id)
        
        logger.info("Fetching book details", extra={
            "book_id": book_id,
            "span_id": span.get_span_context().span_id,
            "trace_id": span.get_span_context().trace_id
        })
        
        try:
            async with httpx.AsyncClient() as client:
                with tracer.start_as_current_span("openlibrary_api_call"):
                    response = await client.get(
                        f"https://openlibrary.org{book_id}.json",
                        timeout=10.0
                    )
                    
                    openlibrary_requests.labels(
                        endpoint="book_details",
                        status=response.status_code
                    ).inc()
                    
                    if response.status_code != 200:
                        raise HTTPException(status_code=404, detail="Book not found")
                    
                    return response.json()
                    
        except httpx.TimeoutException:
            logger.error("OpenLibrary API timeout", extra={"book_id": book_id})
            raise HTTPException(status_code=504, detail="OpenLibrary API timeout")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)