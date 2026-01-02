"""Document parsing API routes (PDF and text files)."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.pdf.parser import DocumentParser
from app.storage.cache import DocumentCache
from app.core.errors import PDFException, create_error_response
from app.core.logging import get_logger


logger = get_logger(__name__)
router = APIRouter(prefix="/api/pdf", tags=["Document"])

# Supported file extensions
SUPPORTED_EXTENSIONS = ('.pdf', '.txt', '.text', '.md', '.markdown')


@router.post("/parse")
async def parse_document(file: UploadFile = File(...)):
    """Parse PDF or text file and cache the extracted text."""
    try:
        filename = file.filename or "unknown"
        
        # Validate file type
        if not filename.lower().endswith(SUPPORTED_EXTENSIONS):
            raise PDFException(
                f"Unsupported file type. Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            )
        
        # Read file content
        content = await file.read()
        
        if not content:
            raise PDFException("Empty file provided")
        
        # Check file size (15MB limit)
        if len(content) > 15 * 1024 * 1024:
            raise PDFException("File size exceeds 15MB limit")
        
        logger.info(f"Parsing document: {filename}")
        
        # Parse document (PDF or text)
        parser = DocumentParser()
        result = await parser.parse_document(content, filename)
        
        # Cache the extracted text
        cache = DocumentCache()
        cache.set_document(
            doc_id=result["doc_id"],
            content=result["extracted_text"],
            metadata=result["meta"]
        )
        
        # Return result without the full text (just metadata)
        return {
            "doc_id": result["doc_id"],
            "meta": result["meta"],
            "message": "Document parsed and cached successfully"
        }
        
    except PDFException as e:
        logger.error(f"Document parsing error: {e.message}")
        raise HTTPException(
            status_code=e.status_code,
            detail=create_error_response(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error parsing document: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": True, "message": f"Internal server error: {str(e)}"}
        )
