"""Custom error handlers and exceptions."""
from typing import Any, Dict, Optional
from fastapi import HTTPException, status


class AppException(Exception):
    """Base exception for application."""
    
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class JIRAException(AppException):
    """JIRA-related exceptions."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"JIRA Error: {message}",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class PDFException(AppException):
    """PDF processing exceptions."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"PDF Processing Error: {message}",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class LLMException(AppException):
    """LLM-related exceptions."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"AI Generation Error: {message}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class ExcelException(AppException):
    """Excel processing exceptions."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Excel Generation Error: {message}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class ValidationException(AppException):
    """Validation exceptions."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Validation Error: {message}",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


def create_error_response(error: AppException) -> Dict[str, Any]:
    """Create standardized error response."""
    return {
        "error": True,
        "message": error.message,
        "details": error.details,
        "status_code": error.status_code
    }
