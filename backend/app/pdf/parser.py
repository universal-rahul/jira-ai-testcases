"""Document parsing module for PDF and text files."""
import io
import fitz  # PyMuPDF
from typing import Dict, Any
from uuid import uuid4
from app.core.errors import PDFException
from app.core.logging import get_logger


logger = get_logger(__name__)


class DocumentParser:
    """Document parser supporting PDF and text files."""
    
    @staticmethod
    async def parse_document(file_content: bytes, filename: str) -> Dict[str, Any]:
        """Parse document content and extract text. Supports PDF and text files."""
        try:
            # Generate unique document ID
            doc_id = str(uuid4())
            
            # Determine file type from extension
            filename_lower = filename.lower()
            
            if filename_lower.endswith('.pdf'):
                return await DocumentParser._parse_pdf(file_content, doc_id)
            elif filename_lower.endswith(('.txt', '.text', '.md', '.markdown')):
                return await DocumentParser._parse_text(file_content, doc_id)
            else:
                # Try to detect if it's text content
                try:
                    text_content = file_content.decode('utf-8')
                    return await DocumentParser._parse_text(file_content, doc_id)
                except UnicodeDecodeError:
                    # Assume PDF if not decodable as text
                    return await DocumentParser._parse_pdf(file_content, doc_id)
                    
        except Exception as e:
            if isinstance(e, PDFException):
                raise
            logger.error(f"Error parsing document: {str(e)}")
            raise PDFException(f"Failed to parse document: {str(e)}")
    
    @staticmethod
    async def _parse_pdf(file_content: bytes, doc_id: str) -> Dict[str, Any]:
        """Parse PDF content and extract text."""
        # Open PDF from bytes
        pdf_document = fitz.open(stream=file_content, filetype="pdf")
        
        # Extract text from all pages
        extracted_text = ""
        page_count = len(pdf_document)
        
        for page_num in range(page_count):
            page = pdf_document[page_num]
            text = page.get_text()
            extracted_text += f"\n--- Page {page_num + 1} ---\n{text}"
        
        pdf_document.close()
        
        if not extracted_text.strip():
            raise PDFException("No text could be extracted from the PDF")
        
        logger.info(f"Successfully parsed PDF with {page_count} pages, doc_id: {doc_id}")
        
        return {
            "doc_id": doc_id,
            "extracted_text": extracted_text,
            "meta": {
                "pages": page_count,
                "text_length": len(extracted_text),
                "type": "pdf"
            }
        }
    
    @staticmethod
    async def _parse_text(file_content: bytes, doc_id: str) -> Dict[str, Any]:
        """Parse text file content."""
        # Try different encodings
        extracted_text = None
        for encoding in ['utf-8', 'utf-16', 'latin-1', 'cp1252']:
            try:
                extracted_text = file_content.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        
        if extracted_text is None:
            raise PDFException("Could not decode text file with supported encodings")
        
        if not extracted_text.strip():
            raise PDFException("No text content found in the file")
        
        logger.info(f"Successfully parsed text file, doc_id: {doc_id}")
        
        return {
            "doc_id": doc_id,
            "extracted_text": extracted_text,
            "meta": {
                "pages": 1,
                "text_length": len(extracted_text),
                "type": "text"
            }
        }


# Keep backward compatibility alias
PDFParser = DocumentParser
