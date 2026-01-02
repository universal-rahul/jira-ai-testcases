"""In-memory cache for documents."""
import time
from typing import Dict, Any, Optional
from threading import Lock
from app.core.config import get_settings
from app.core.logging import get_logger


logger = get_logger(__name__)
settings = get_settings()


class DocumentCache:
    """Simple in-memory cache for PDF documents."""
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        """Singleton pattern for cache."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize cache."""
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = settings.max_cache_size
        self.ttl = settings.cache_ttl
    
    def set_document(self, doc_id: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Store document in cache."""
        # Check cache size limit
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])
            del self.cache[oldest_key]
            logger.info(f"Evicted oldest cache entry: {oldest_key}")
        
        self.cache[doc_id] = {
            "content": content,
            "metadata": metadata or {},
            "timestamp": time.time()
        }
        logger.info(f"Cached document: {doc_id}")
    
    def get_document(self, doc_id: str) -> Optional[str]:
        """Retrieve document from cache."""
        if doc_id not in self.cache:
            return None
        
        entry = self.cache[doc_id]
        
        # Check if expired
        if time.time() - entry["timestamp"] > self.ttl:
            del self.cache[doc_id]
            logger.info(f"Cache entry expired: {doc_id}")
            return None
        
        return entry["content"]
    
    def get_metadata(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get document metadata."""
        if doc_id in self.cache:
            return self.cache[doc_id].get("metadata")
        return None
    
    def clear(self):
        """Clear all cached documents."""
        self.cache.clear()
        logger.info("Cache cleared")
