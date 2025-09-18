"""
Logging configuration for the MiniTel-Lite client
Provides structured logging with JSON formatting and console output
"""

import os
import sys
import json
import logging
import structlog
from datetime import datetime
from pythonjsonlogger import jsonlogger

# Constants
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = "logs"

def setup_logging(enable_json=True):
    """
    Configure structured logging for the application
    
    Args:
        enable_json (bool): Whether to enable JSON logging to file
    """
    # Ensure log directory exists
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    # Generate log filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(LOG_DIR, f"minitel_{timestamp}.log")
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            processor=structlog.dev.ConsoleRenderer(colors=True)
        )
    )
    
    # Create JSON file handler if enabled
    handlers = [console_handler]
    if enable_json:
        json_handler = logging.FileHandler(log_file)
        json_handler.setFormatter(
            jsonlogger.JsonFormatter(
                "%(timestamp)s %(level)s %(name)s %(message)s"
            )
        )
        handlers.append(json_handler)
    
    # Configure logging
    logging.basicConfig(
        format="%(message)s",
        level=getattr(logging, LOG_LEVEL.upper()),
        handlers=handlers
    )
    
    # Create logger
    logger = structlog.get_logger()
    logger.info(
        "logging_initialized",
        log_level=LOG_LEVEL,
        json_enabled=enable_json,
        log_file=log_file if enable_json else None
    )
    
    return logger

def get_logger(name):
    """
    Get a logger instance for a specific module
    
    Args:
        name (str): Module name for the logger
        
    Returns:
        structlog.BoundLogger: Configured logger instance
    """
    return structlog.get_logger(name)
