import json
import time
import logging
import requests
from datetime import datetime

class LokiHandler(logging.Handler):
    def __init__(self, loki_url="http://loki:3100/loki/api/v1/push", service_name="library"):
        super().__init__()
        self.loki_url = loki_url
        self.service_name = service_name
        
    def emit(self, record):
        try:
            # Format the log record
            log_entry = {
                "timestamp": datetime.fromtimestamp(record.created).isoformat() + "Z",
                "level": record.levelname,
                "message": record.getMessage(),
                "service": self.service_name,
                "logger": record.name,
            }
            
            # Add extra fields if present
            if hasattr(record, 'trace_id'):
                log_entry['trace_id'] = str(record.trace_id)
            if hasattr(record, 'span_id'):
                log_entry['span_id'] = str(record.span_id)
                
            # Create Loki payload
            payload = {
                "streams": [
                    {
                        "stream": {
                            "service": self.service_name,
                            "level": record.levelname,
                            "job": "direct_push"
                        },
                        "values": [
                            [str(int(record.created * 1000000000)), json.dumps(log_entry)]
                        ]
                    }
                ]
            }
            
            # Send to Loki (non-blocking)
            try:
                requests.post(self.loki_url, json=payload, timeout=1)
            except:
                pass  # Don't fail if Loki is unavailable
                
        except Exception:
            pass  # Don't fail the application if logging fails