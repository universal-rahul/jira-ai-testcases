"""Logging configuration for the application."""
import logging
import sys
from typing import Any, Dict


class SensitiveDataFilter(logging.Filter):
    """Filter to remove sensitive data from logs."""
    
    SENSITIVE_KEYS = {
        'password', 'token', 'api_key', 'apikey', 'secret',
        'jira_api_token', 'openai_api_key', 'authorization'
    }
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter out sensitive information from log records."""
        if hasattr(record, 'msg'):
            # Check if message contains sensitive keywords
            msg_lower = str(record.msg).lower()
            for key in self.SENSITIVE_KEYS:
                if key in msg_lower:
                    # Redact the value
                    record.msg = self._redact_message(str(record.msg), key)
        
        # Filter args if present
        if hasattr(record, 'args') and record.args:
            record.args = self._redact_args(record.args)
        
        return True
    
    def _redact_message(self, message: str, key: str) -> str:
        """Redact sensitive values in message."""
        import re
        # Pattern to find key-value pairs
        patterns = [
            rf'{key}["\']?\s*[:=]\s*["\']?([^"\'\s,}}]+)',
            rf'{key.upper()}["\']?\s*[:=]\s*["\']?([^"\'\s,}}]+)'
        ]
        
        for pattern in patterns:
            message = re.sub(pattern, f'{key}=***REDACTED***', message, flags=re.IGNORECASE)
        
        return message
    
    def _redact_args(self, args: Any) -> Any:
        """Redact sensitive values in args."""
        if isinstance(args, dict):
            return {
                k: '***REDACTED***' if any(s in k.lower() for s in self.SENSITIVE_KEYS) else v
                for k, v in args.items()
            }
        return args


def setup_logging(level: str = "INFO") -> None:
    """Configure application logging."""
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers = []
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Add sensitive data filter
    sensitive_filter = SensitiveDataFilter()
    console_handler.addFilter(sensitive_filter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Disable specific noisy loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)
