import logging
import sys
from pythonjsonlogger import jsonlogger

def setup_logging():
    # Create formatters
    json_formatter = jsonlogger.JsonFormatter()
    
    # Console handler (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(json_formatter)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.handlers = []  # Clear existing handlers
    logger.addHandler(console_handler)
    
    # Ensure all logs are flushed immediately
    console_handler.flush()
    
    return logger